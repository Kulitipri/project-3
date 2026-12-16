"""Tuần 8. Kiểm tra độ nhạy với thay đổi nhân tạo, không gán nhãn lỗi nghiệp vụ.

Chỉ thay sau w sự kiện trên Normal eval có từ vựng đã biết. Loại biến thể trùng
một phiên Normal có thật. Một biến thể mỗi loại trên mỗi chuỗi gốc phân biệt,
trọng số bằng số block có chuỗi đó. Nhóm xa đổi vị trí cách nhau 3..w, giữ
nguyên tập bộ ba được chấm, do đó giữ nguyên điểm cực đại Markov hai bước.
Cả hai mô hình chuỗi chấm từ sự kiện w+1, không kèm luật. PCA và luật hiếm
xem cả phiên. Cùng trần FP/giờ trên tune, ngưỡng nghiêm ngặt khi đồng điểm.
Đo phần phát hiện mới trên cùng cặp, bootstrap theo chuỗi gốc. Chỉ coi là
lợi thế khi cận dưới 95% so với đối chứng tốt nhất > 0 và ngân sách eval đạt.
rank_new là chẩn đoán thứ hạng offline trước cùng số Normal, không dùng để chọn
tham số hay phát cảnh báo. Tính cả Normal đồng điểm vào ngân sách.
"""
import argparse
from collections import Counter

import numpy as np
import pandas as pd
import torch

from src.baselines import build_count_matrix, pca_scores
from src.config import load_config
from src.ensemble import load_seed_models
from src.model import DeepLogEnsemble
from src.model_selection import load_test_with_tune_mask, make_features
from src.stream_compare import markov_probability, unigram_frequencies
from src.utils import ensure_dir, load_json, run_metadata, save_json


def triples(q, start):
    return set(zip(q[start-2:], q[start-1:], q[start:]))


def variants(q, w, normal, rare, rng):
    """Duyệt theo thứ tự ngẫu nhiên có seed, không chọn theo điểm mô hình."""
    if len(q) <= w:
        return
    indices = rng.permutation(np.arange(w, len(q))).tolist()
    for kind in ("swap", "delete", "repeat", "rare", "distant"):
        if kind == "rare" and not rare:
            continue
        for i in indices:
            if kind == "swap":
                if i + 1 == len(q) or q[i] == q[i+1]:
                    continue
                t = q[:i] + (q[i+1], q[i]) + q[i+2:]
            elif kind == "delete":
                t = q[:i] + q[i+1:]
            elif kind == "repeat":
                t = q[:i] + (q[i],) + q[i:]
            elif kind == "rare":
                t = q[:i] + (int(rng.choice(rare)),) + q[i:]
            else:
                for j in range(i+3, min(len(q), i+w+1)):
                    if q[i] == q[j]:
                        continue
                    t = q[:i] + (q[j],) + q[i+1:j] + (q[i],) + q[j+1:]
                    if t not in normal and triples(t, w) == triples(q, w):
                        break
                else:
                    continue
            if t not in normal and len(t) > w:
                yield kind, t
                break


def cutoff(scores, hours, budget):
    """Báo nếu điểm > ngưỡng. Không tách các mẫu bằng điểm."""
    allowed = int(hours * budget)
    if allowed >= len(scores):
        return -np.inf
    return float(np.sort(scores)[::-1][allowed])


@torch.no_grad()
def scores(cfg, train, seqs, freq, w, params):
    root = cfg["paths"]["results_dir"]
    pca = load_json(root / "model_selection_earliest.json")["by_fit_on"]["pca"]["train_normal"]["params"]
    unigrams = unigram_frequencies(train)
    x, (z,) = make_features(pca["features"], build_count_matrix(train, len(unigrams)),
                            [build_count_matrix(seqs, len(unigrams))])
    _, (error,) = pca_scores(x, [z], pca["param"])
    result = {"pca": error, "rare": np.array([-min(freq[e] for e in s) for s in seqs])}
    ids = {}
    rows = [[ids.setdefault(q[i-w:i+1], len(ids)) for i in range(w, len(q))] for q in seqs]
    pairs = torch.tensor(list(ids))
    model = DeepLogEnsemble(load_seed_models(cfg, "cpu")[0]).eval()
    prob = torch.cat([model(b[:, :w]).exp().gather(1, b[:, w:])[:, 0]
                      for b in pairs.split(cfg["train"]["batch_size"])]).double().numpy()
    markov = markov_probability(train, pairs.numpy(), w, 3)
    for name, p, eps in [("deeplog", prob, params["ensemble"]["mixed"]["eps"]),
                         ("markov2", markov, params["markov"]["eps"])]:
        surprise = -np.log(np.maximum((1-eps)*p + eps*unigrams[pairs[:, w].numpy()], 1e-30))
        result[name] = np.array([max((surprise[j] for j in r), default=0.) for r in rows])
    return result


def normal_rank(values, normals):
    """Số phiên Normal có điểm lớn hơn hoặc bằng điểm từng chuỗi."""
    return len(normals) - np.searchsorted(np.sort(normals), values, side="left")


def interval(hits, weights, draws, rng):
    """Lấy mẫu lại theo cặp, lấy max đối chứng ngay trong mỗi lần lấy mẫu."""
    if len(weights) < 2:
        return [np.nan, np.nan]
    dl = hits["deeplog"].to_numpy()
    others = hits.drop(columns="deeplog").to_numpy()
    deltas = []
    for _ in range(draws):
        ix = rng.integers(len(weights), size=len(weights))
        deltas.append((weights[ix] @ dl[ix] - max(weights[ix] @ others[ix])) / weights[ix].sum())
    return np.percentile(deltas, [2.5, 97.5])


def main(cfg):
    paths, settings, w = cfg["paths"], cfg["week8"], cfg["model"]["window_size"]
    if cfg["split"]["strategy"] != "chronological" or cfg["streaming"]["tune_mode"] != "earliest":
        raise ValueError("Cần chia theo thời gian và tune earliest")
    params = load_json(paths["results_dir"] / "stream" / "compare.json")["chosen"]
    train = [tuple(q) for part in ("train", "val")
             for q in pd.read_pickle(paths["splits_dir"] / f"{part}.pkl").EventSequence]
    test, tune, ev, _ = load_test_with_tune_mask(cfg, "earliest")
    split = test.attrs["split"]
    normal = test.Label.to_numpy() == 0
    seq = test.EventSequence.map(tuple)
    observed = set(train) | set(seq[normal])
    freq = Counter(e for q in train for e in set(q))
    rare = sorted(e for e in freq if freq[e] <= params["ensemble"]["rules"]["c"])
    known = set().union(*(triples(q, 2) for q in train))
    rng = np.random.default_rng(cfg["seed"])
    unique = dict.fromkeys(seq[(ev | tune) & normal])
    ids = {q: i for i, q in enumerate(unique)}
    changes = []
    for q, n in Counter(seq[ev & normal]).items():
        if not set(q) <= freq.keys():
            continue
        for kind, t in variants(q, w, observed, rare, rng):
            changes.append((kind, ids[q], ids.setdefault(t, len(ids)), n, Counter(q) == Counter(t),
                            triples(t, 2) <= known, triples(q, w) == triples(t, w)))
    data = pd.DataFrame(changes, columns=["kind", "old", "new", "n", "same_counts", "known_triples", "same_triples"])
    result = scores(cfg, train, list(ids), freq, w, params)
    calibration, rows = {}, []
    max_fp = int(settings["fp_budget_per_hour"] * split["eval"]["hours"])
    negative_ids = seq[ev & normal].map(ids.get).to_numpy()
    for name, values in result.items():
        t = values[seq[tune & normal].map(ids.get).to_numpy()]
        threshold = cutoff(t, split["tune"]["hours"], settings["fp_budget_per_hour"])
        pred = values > threshold
        calibration[name] = dict(threshold=threshold, tune_fp_hour=float((t > threshold).sum()/split["tune"]["hours"]),
                                 eval_fp_hour=float(pred[negative_ids].sum()/split["eval"]["hours"]))
        rank = normal_rank(values, values[negative_ids])
        data[name+"_rank"] = (rank[data.new] <= max_fp) & (rank[data.old] > max_fp)
        data[name] = pred[data.new] & ~pred[data.old]
        data[name+"_raw"] = pred[data.new]
        data[name+"_up"] = values[data.new] > values[data.old]
    keys = ["kind", "same_counts", "known_triples", "same_triples"]
    for fields in [keys[:1], keys]:
        for group, part in data.groupby(fields):
            weights = part.n.to_numpy()
            lo, hi = interval(part[list(result)], weights, settings["bootstrap_draws"], rng)
            rank_hits = pd.DataFrame({name: part[name+"_rank"] for name in result})
            rank_lo, rank_hi = interval(rank_hits, weights, settings["bootstrap_draws"], rng)
            for name in result:
                rows.append(dict(zip(fields, group), model=name, sessions=int(weights.sum()), unique=len(part),
                                 recall=np.average(part[name+"_raw"], weights=weights),
                                 new_detection=np.average(part[name], weights=weights),
                                 score_increased=np.average(part[name+"_up"], weights=weights),
                                 dl_delta_low=lo, dl_delta_high=hi, **calibration[name],
                                 rank_new=np.average(rank_hits[name], weights=weights),
                                 rank_delta_low=rank_lo, rank_delta_high=rank_hi))
    out = ensure_dir(paths["results_dir"] / "week8")
    pd.DataFrame(rows).to_csv(out / "injection.csv", index=False)
    save_json(dict(meta=run_metadata(cfg), split=split, calibration=calibration, rank_max_fp=max_fp,
                   budget_met=all(m["eval_fp_hour"] <= settings["fp_budget_per_hour"] for m in calibration.values())), out / "injection.json")
    print(pd.DataFrame(rows[:data.kind.nunique()*len(result)]).round(4).to_string(index=False))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", default="configs/config.yaml")
    main(load_config(parser.parse_args().config))
