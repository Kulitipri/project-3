"""Tuần 8. So tuần 7 (exact) với gộp theo mẫu, cùng thời điểm kết thúc quan sát.
Câu trả lời về lúc max(kết thúc phiên, lúc hỏi) + delay. Không dùng nhãn chưa đến.
Đối chiếu mô phỏng theo quyết định với phát lại từng sự kiện cho DeepLog ghép, trễ đầu tiên.
"""
import argparse
import heapq

import numpy as np
import pandas as pd

from src.config import load_config
from src.ensemble import load_seed_models
from src.hybrid_detect import ops_metrics
from src.pending_feedback import PendingFeedback
from src.stream_compare import Stream, feedback, pair_triggers
from src.stream_demo import FeedbackReplay, build_detector, by_second, replay_order
from src.stream_feedback import decisions
from src.time_split import subset_hours
from src.utils import ensure_dir, load_json, run_metadata, save_json


def grouped(s, triggers, unseen, completion, delay, flip, cfg, probe=False, hold=True, extended=False,
            adaptive=None, pair_scores=None):
    settings = cfg["streaming"]
    timeout = cfg["week8"]["extended_timeout_sec" if extended else "group_timeout_sec"]
    groups = PendingFeedback(timeout, probe, hold, adaptive)
    rng = np.random.default_rng(cfg["seed"])
    k, wait = settings["feedback_k"], settings["feedback_wait"]
    # Cùng giây: trả lời, đạt k, hết hạn xác nhận, hết hạn nhóm.
    queue = []
    for b, positions in triggers.items():
        seq, times = s.seqs[b], s.times[b]
        rows = decisions([seq], [times], [positions], k, wait)[0]
        for i, (at, key) in zip(positions, rows):
            timer = i + k >= len(times) or times[i+k] > times[i] + wait
            if at <= s.stream_end and unseen[b] > at and completion[b] >= at:
                queue.append((at, 2 if timer else 1, b, i, key))
    heapq.heapify(queue)
    first = np.minimum(unseen, completion)
    asked = 0
    emitted = set()
    while queue:
        at, kind, b, i, key = heapq.heappop(queue)
        if at > s.stream_end:
            break
        if kind in (0, 3):
            label = int(s.y[b]) ^ int(rng.random() < flip) if kind == 0 else None
            for other in groups.close(key, b, label, at=at):
                if first[other] >= at:
                    first[other] = at
                    emitted.add(other)
            continue
        if b in emitted:
            continue
        score = None if adaptive is None else pair_scores[s.pair[s.first_row[b] + i - s.window]]
        send, ask = groups.submit(key, b, None, at=at, score=score)
        if send:
            first[b] = at
            emitted.add(b)
        if ask:
            asked += 1
            heapq.heappush(queue, (max(at, s.t_end[b]) + delay, 0, b, i, key))
            heapq.heappush(queue, (at + groups.timeout, 3, b, i, key))
    return first, asked


def flip_draws(s, triggers, unseen, completion, delay, flip, cfg):
    """Lặp mô phỏng nhãn sai với nhiều seed: một câu trả lời sai ảnh hưởng cả nhóm nên một lượt là chưa đủ."""
    st = cfg["streaming"]
    for draw in range(cfg["week8"]["flip_draws"]):
        base, n = feedback(s, triggers, unseen, completion, None, "exact", 0, st["feedback_k"], st["feedback_wait"],
                           delay, flip, draw)
        variants = {"exact": (np.minimum.reduce([base, unseen, completion]), n),
                    "ask_only": grouped(s, triggers, unseen, completion, delay, flip, {**cfg, "seed": draw},
                                        probe=True, hold=False)}
        for mode, (alerts, asked) in variants.items():
            hit = np.isfinite(alerts) & s.is_eval
            yield dict(draw=draw, mode=mode, asked_whole_stream=asked, fp=int((hit & (s.y == 0)).sum()),
                       fn=int((s.is_eval & (s.y == 1) & ~hit).sum()))


def replay(s, cfg, score, hold, adaptive=None):
    detector, _ = build_detector(cfg, score)
    operator = FeedbackReplay(detector, cfg, s.t_end, s.y, hold, adaptive)
    first = np.full(s.n, np.inf)
    for second, batch in by_second(*replay_order(pd.Series(s.times), pd.Series(s.seqs))):
        for a in operator.step(second, batch):
            if a.first:
                first[a.block] = a.time
    for a in operator.collect(detector.finish(s.stream_end)):
        if a.first:
            first[a.block] = a.time
    return first, operator.asked


def main(cfg):
    if cfg["split"]["strategy"] != "chronological" or cfg["streaming"]["tune_mode"] != "earliest":
        raise ValueError("Cần chia theo thời gian và tune earliest")
    st = cfg["streaming"]
    root = cfg["paths"]["results_dir"]
    out = ensure_dir(root / "week8")
    params = load_json(root / "stream" / "compare.json")["chosen"]
    s = Stream(cfg)
    masks = {"eval": s.is_eval, "holdout": s.is_eval & (s.t0 > st["holdout_hour"] * 3600)}
    unseen = s.rare_times(0)
    models, _ = load_seed_models(cfg, "cpu")
    rows, flips, reference = [], [], {}
    for source in ("ensemble", "rare", f'seed{cfg["seed"]}'):
        if source == "rare":
            par = params["ensemble"]["rules"]
            triggers = {}
            for b, seq in enumerate(s.seqs):
                pos = [i for i, e in enumerate(seq) if 0 < s.session_freq[e] <= par["c"]]
                if pos:
                    triggers[b] = pos
        else:
            par = params[source]["mixed"]
            active = models if source == "ensemble" else [models[cfg["robustness"]["seeds"].index(cfg["seed"])]]
            prob, _, _ = s.lstm(active)
            triggers = pair_triggers(s, s.surprisal(prob, par["eps"]) > par["threshold"])
        comp = s.completion(par["m"])
        primary = st["label_delays_sec"][0]
        for delay, flip in ([(d, 0) for d in st["label_delays_sec"]] + [(primary, f) for f in st["label_flips"]]):
            base, questions = feedback(s, triggers, unseen, comp, None, "exact", 0, st["feedback_k"],
                                       st["feedback_wait"], delay, flip, cfg["seed"])
            base = np.minimum.reduce([base, unseen, comp])
            variants = {"exact": (base, questions)}
            for name, options in (("group", {}), ("probe", dict(probe=True)),
                                  ("ask_only", dict(probe=True, hold=False)),
                                  ("extended", dict(probe=True, extended=True))):
                variants[name] = grouped(s, triggers, unseen, comp, delay, flip, cfg, **options)
            if source != "rare" and delay == primary and not flip:
                score = "mixed" if source == "ensemble" else "single"
                reference[score, "ask_only"] = variants["ask_only"]
                if score == "mixed":
                    reference[score, "probe"] = variants["probe"]
            for mode, (result, n) in variants.items():
                for subset, mask in masks.items():
                    if not mask.any():
                        continue
                    positive = mask & (s.y == 1)
                    late = positive & np.isfinite(result) & (result > base)
                    rows.append(dict(source=source, delay=delay, flip=flip, mode=mode, subset=subset,
                                     asked_whole_stream=n, delayed_tp=int(late.sum()),
                                     extra_median_sec=float(np.median(result[late]-base[late])) if late.any() else 0,
                                     lost_tp=int((positive & np.isfinite(base) & ~np.isfinite(result)).sum()),
                                     **ops_metrics(s.y[mask], result[mask], s.t0[mask], subset_hours(s.t0, mask))))
        for flip in st["label_flips"]:
            flips.extend(dict(source=source, flip=flip, **row)
                         for row in flip_draws(s, triggers, unseen, comp, primary, flip, cfg))
        print(f"Đã mô phỏng {source}", flush=True)
    pd.DataFrame(rows).to_csv(out / "grouping.csv", index=False)
    pd.DataFrame(flips).to_csv(out / "grouping_flips.csv", index=False)
    checks = {}
    for (score, mode), (ref, ref_asked) in reference.items():
        online, n = replay(s, cfg, score, hold=mode == "probe")
        diff = int((ref != online).sum())
        checks[f"{score}/{mode}"] = dict(different_blocks=diff, asked=n, reference_asked=ref_asked)
        if diff or n != ref_asked:
            raise AssertionError(f"{mode}: khác {diff} block, số câu hỏi {n} so với {ref_asked}")
    save_json(dict(meta=run_metadata(cfg), blocks=s.n, checks=checks), out / "grouping.json")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", default="configs/config.yaml")
    main(load_config(parser.parse_args().config))
