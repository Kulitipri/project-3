"""Đối chứng từng thành phần trên các cửa sổ của walk_forward.

Mỗi bộ chấm chuỗi chọn tham số theo F1 tune của chính bộ chấm đó kèm hai luật.
Tập tune nhỏ làm nhiều cấu hình hoà nhau, nên không lấy cấu hình đầu lưới mà
chấm mọi cấu hình hoà rồi báo trung vị, thấp nhất và cao nhất trên test.
Cấu hình giữ nguyên khi thêm luật, chờ xác nhận, phản hồi và gộp câu hỏi. Mọi
phương pháp dùng chung một hạn nhân bản (hoà thì lấy hạn ngắn nhất).
PCA và Isolation Forest chọn theo F1 riêng, cùng cách xử lý hoà.
Phản hồi bắt đầu rỗng mỗi lượt.
"""
import itertools

import numpy as np
import pandas as pd

from src.baselines import build_count_matrix
from src.detect import config_differences, load_model
from src.hybrid_detect import ops_metrics
from src.model_selection import best_threshold, run_config
from src.stream_compare import StreamData, pair_triggers
from src.stream_feedback import decisions, simulate
from src.stream_grouping import grouped
from src.utils import get_logger, load_json, save_json

logger = get_logger(__name__)


def f1(y, pred):
    return 2 * np.count_nonzero(pred & (y == 1)) / max(int(y.sum()) + int(pred.sum()), 1)


def maxima(s, scores):
    out = np.full(s.n, -np.inf)
    np.maximum.at(out, s.block, scores[s.pair])
    return out


def tied(candidates):
    """candidates: [(cấu hình, F1 tune)]. Giữ mọi cấu hình đạt F1 cao nhất, không ưu tiên thứ tự lưới."""
    best = max(value for _, value in candidates)
    return dict(f1=best, tried=len(candidates), configs=[c for c, value in candidates if value >= best - 1e-12])


def tune_stream(s, model):
    """Chỉ nhận các phiên tune đã kết thúc. Trả về mọi cấu hình hoà của từng bộ chấm."""
    cfg, y = s.cfg, s.y
    st, hybrid = cfg["streaming"], cfg["hybrid"]
    unseen = np.isfinite(s.rare_times(0))
    margin = max(hybrid["deadline_margins"], key=lambda m: f1(y, unseen | np.isfinite(s.completion(m))))
    rules = unseen | np.isfinite(s.completion(margin))
    p, ranks, _ = s.lstm([model])
    max_rank = maxima(s, ranks)

    def surprisal(prob, mixtures, **extra):
        out = []
        for eps in mixtures:
            peak = maxima(s, s.surprisal(prob, eps))
            out += [(dict(extra, eps=eps, threshold=t), f1(y, rules | (peak > t))) for t in st["surprisal_grid"]]
        return out

    cuts = sorted({int(x * len(s.train)) for x in st["rare_fractions"]})
    return dict(margin=margin,
                rank=tied([(dict(g=g), f1(y, rules | (max_rank > g))) for g in range(1, hybrid["max_top_g"] + 1)]),
                rare=tied([(dict(c=c), f1(y, rules | np.isfinite(s.rare_times(c)))) for c in cuts]),
                pure=tied(surprisal(p, [0])),
                mixed=tied(surprisal(p, st["mix_eps"])),
                markov=tied([x for k in st["markov_orders"] for x in surprisal(s.markov(k), st["mix_eps"], order=k)]))


def counts(cfg, seqs):
    return build_count_matrix(seqs, len(load_json(cfg["paths"]["event_index"])) + 1)


def threshold_interval(y, scores):
    """Mọi ngưỡng trong (điểm liền dưới, ngưỡng tốt nhất] cho cùng dự đoán trên tune: lấy hai đầu và điểm giữa."""
    high, value = best_threshold(y, scores)
    below = scores[scores < high]
    if not len(below):
        return [high], value
    low = float(np.nextafter(below.max(), np.inf))
    return sorted({low, (low + high) / 2, high}), value


def tune_classical(s):
    """Cùng lưới với model_selection, chỉ học trên các phiên Normal trong lịch sử."""
    cfg, sel = s.cfg, s.cfg["select"]
    vectors, inverse = np.unique(counts(cfg, s.seqs), axis=0, return_inverse=True)
    x = {"train_normal": counts(cfg, s.train), "tune": vectors, "eval": vectors}
    choices = {}
    for method, params in (("pca", sel["pca_n_components"]), ("iforest", sel["iforest_n_estimators"])):
        found = []
        for feature, value in itertools.product(sel[f"{method}_features"], params):
            spec = dict(features=feature, param=value, fit_on="train_normal")
            scores, _ = run_config(method, spec, x, cfg["seed"])
            thresholds, score = threshold_interval(s.y, scores[inverse])
            found += [(dict(spec=spec, threshold=t), score) for t in thresholds]
        choices[method] = tied(found)
    return choices


def classical_times(s, choices):
    vectors, inverse = np.unique(counts(s.cfg, s.seqs), axis=0, return_inverse=True)
    x = {"train_normal": counts(s.cfg, s.train), "tune": vectors, "eval": vectors}
    for method, choice in choices.items():
        cache = {}
        for config in choice["configs"]:
            key = tuple(config["spec"].values())
            if key not in cache:
                cache[key] = run_config(method, config["spec"], x, s.cfg["seed"])[0][inverse]
            yield method, np.where(cache[key] >= config["threshold"], s.t_end, np.inf)


def response_times(s, triggers, unseen, completion):
    """Thời điểm phát hiện cho các biến thể chờ, hỏi từng block và chỉ gộp câu hỏi."""
    cfg, st = s.cfg, s.cfg["streaming"]
    delay = st["label_delays_sec"][0]
    dec = decisions(s.seqs, s.times, [triggers.get(i, ()) for i in range(s.n)], st["feedback_k"], st["feedback_wait"])
    for name, lag in (("wait", None), ("feedback", delay)):
        at = simulate(dec, s.y, s.t_end, unseen, completion, s.stream_end, lag)
        yield name, np.minimum.reduce([unseen, completion, at]), int(np.isfinite(at).sum()) if lag is not None else 0
    at, asked = grouped(s, triggers, unseen, completion, delay, 0, cfg, probe=True, hold=False)
    yield "ask_only", at, asked


def hot_pairs(s, choice, method, prob):
    """(mặt nạ cặp vượt ngưỡng, số cấu hình cho đúng mặt nạ đó). Cấu hình trùng quyết định chỉ chấm một lần."""
    groups = {}
    for config in choice[method]["configs"]:
        p = prob[config["order"]] if method == "markov" else prob
        hot = s.surprisal(p, config["eps"]) > config["threshold"]
        key = hot.tobytes()
        groups[key] = hot, groups.get(key, (None, 0))[1] + 1
    return list(groups.values())


def frozen_times(cfg, frozen, test, end):
    """Đối chứng không huấn luyện/chọn lại từ sau lần đầu. Cùng reset phản hồi khi đổi cửa sổ."""
    model, history, choice = frozen
    s = StreamData(cfg, history, test, end)
    unseen, deadline = s.rare_times(0), s.completion(choice["margin"])
    for hot, n in hot_pairs(s, choice, "mixed", s.lstm([model])[0]):
        yield *grouped(s, pair_triggers(s, hot), unseen, deadline, cfg["streaming"]["label_delays_sec"][0], 0, cfg,
                       probe=True, hold=False), n


def evaluate(cfg, name, plan, train, val, tune, test, stream_end, frozen):
    model_dir = cfg["paths"]["model_dir"] / "week8" / "walk_forward" / name
    model = load_model(model_dir / "deeplog_best.pt", "cpu")
    if diffs := config_differences(model.meta, cfg):
        raise ValueError(f"{name} không khớp cấu hình: {diffs}")
    history = pd.concat([train, val])
    past = StreamData(cfg, history, tune, plan["test_start"] * 3600 - 1)
    choice = tune_stream(past, model)
    classical = tune_classical(past)
    save_json(dict(stream=choice, classical=classical, epoch=model.meta["best_epoch"],
                   replica_event=past.cfg["hybrid"]["replica_event"], deadline_sec=past.deadline),
              cfg["paths"]["results_dir"] / "week8" / "walk_forward" / name / "choices.json")

    s = StreamData(cfg, history, test, stream_end)
    hours = plan["test_stop"] - plan["test_start"]
    rows = []

    def add(method, alert, asked=0, configs=1):
        """configs: số cấu hình hoà trên tune cho đúng quyết định này, dùng làm trọng số khi lấy trung vị."""
        rows.append(dict(fold=plan["fold"], method=method, configs=configs, hours=hours, asked=asked,
                         **ops_metrics(s.y, alert, s.t0, hours)))

    for method, alert in classical_times(s, classical):
        add(method, alert)
    unseen, deadline = s.rare_times(0), s.completion(choice["margin"])
    rules = np.minimum(unseen, deadline)
    add("unseen", unseen)
    add("deadline", deadline)
    add("rules", rules)
    p, ranks, _ = s.lstm([model])
    add("rank_default", s.first_crossing(ranks > cfg["detect"]["top_g"]))
    for config in choice["rank"]["configs"]:
        rank = s.first_crossing(ranks > config["g"])
        add("rank", rank)
        add("rank_rules", np.minimum(rules, rank))
    for hot, n in hot_pairs(s, choice, "pure", p):
        raw = s.first_crossing(hot)
        add("pure", raw, configs=n)
        add("pure_rules", np.minimum(rules, raw), configs=n)

    def chain(method, raw, triggers, n):
        add(method, raw, configs=n)
        add(method + "_rules", np.minimum(rules, raw), configs=n)
        if method == "mixed":
            add("mixed_unseen", np.minimum(unseen, raw), configs=n)
            add("mixed_deadline", np.minimum(deadline, raw), configs=n)
        for suffix, times, asked in response_times(s, triggers, unseen, deadline):
            add(method + "_" + suffix, times, asked, n)
            if method == "mixed" and suffix == "ask_only" and frozen is None:
                add("frozen_ask_only", times, asked, n)

    for config in choice["rare"]["configs"]:
        triggers = {}
        for b, seq in enumerate(s.seqs):
            pos = [i for i, event in enumerate(seq) if 0 < s.session_freq[event] <= config["c"]]
            if pos:
                triggers[b] = pos
        chain("rare", s.rare_times(config["c"]), triggers, 1)
    markov = {k: s.markov(k) for k in {config["order"] for config in choice["markov"]["configs"]}}
    for method, prob in (("mixed", p), ("markov", markov)):
        for hot, n in hot_pairs(s, choice, method, prob):
            chain(method, s.first_crossing(hot), pair_triggers(s, hot), n)
    if frozen is None:
        frozen = model, history, choice
    else:
        for times, asked, n in frozen_times(cfg, frozen, test, stream_end):
            add("frozen_ask_only", times, asked, n)
    logger.info("%s: %d dòng, epoch tốt nhất %d, số cấu hình hoà %s", name, len(rows), model.meta["best_epoch"],
                {k: f'{len(v["configs"])}/{v["tried"]}' for k, v in {**choice, **classical}.items() if k != "margin"})
    return rows, frozen


METRICS = ["f1", "precision", "recall", "tp", "fp", "fn", "fp_per_hour", "latency_median_sec", "asked"]


def per_fold(table):
    """Một dòng mỗi lượt và phương pháp: trung vị mọi cấu hình hoà, kèm F1 thấp nhất và cao nhất."""
    rows = []
    for (fold, method), part in table.groupby(["fold", "method"]):
        full = part.loc[part.index.repeat(part.configs)]
        rows.append(dict(fold=fold, method=method, hours=part.hours.iloc[0], configs=len(full),
                         **full[METRICS].astype(float).median().to_dict(),
                         f1_low=full.f1.min(), f1_high=full.f1.max()))
    return pd.DataFrame(rows)


def summarize(table, out):
    folds = per_fold(table)
    if not folds.groupby("method").size().eq(table.fold.nunique()).all():
        raise ValueError("Mỗi phương pháp phải có kết quả ở mọi cửa sổ")
    table.to_csv(out / "metrics.csv", index=False)
    folds.to_csv(out / "by_fold.csv", index=False)
    group = folds.groupby("method")
    summary = group[["f1", "precision", "recall", "fp_per_hour", "latency_median_sec", "asked"]].agg(["mean", "std", "min", "max"])
    summary.columns = ["_".join(cols) for cols in summary.columns]
    # Mọi lượt cùng gặp cấu hình hoà xấu nhất / tốt nhất.
    summary["f1_mean_low"], summary["f1_mean_high"] = group.f1_low.mean(), group.f1_high.mean()
    summary["f1_worst"] = group.f1_low.min()
    totals = group[["tp", "fp", "fn", "hours", "asked"]].sum()
    totals["pooled_f1"] = 2*totals.tp / (2*totals.tp + totals.fp + totals.fn)
    totals["pooled_fp_hour"] = totals.fp / totals.hours
    summary.join(totals).to_csv(out / "summary.csv")
    pairs = [("frozen_ask_only", "mixed_ask_only"), ("rank_default", "rank"),
             ("rank", "pure"), ("pure", "mixed"), ("rank", "mixed"),
             ("mixed", "mixed_rules"), ("rules", "mixed_rules"),
             ("mixed_deadline", "mixed_rules"), ("mixed_unseen", "mixed_rules"),
             ("rare_ask_only", "mixed_ask_only"), ("markov_ask_only", "mixed_ask_only")]
    for source in ("mixed", "markov", "rare"):
        steps = [source + "_" + k for k in ("rules", "wait", "feedback", "ask_only")]
        pairs.extend(zip(steps, steps[1:]))
    rows = []
    for fold, frame in folds.groupby("fold"):
        values = frame.set_index("method")[METRICS]
        for before, after in pairs:
            rows.append(dict(fold=fold, before=before, after=after, **(values.loc[after] - values.loc[before]).to_dict()))
    pd.DataFrame(rows).to_csv(out / "ablation.csv", index=False)
