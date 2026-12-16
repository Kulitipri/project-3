"""Bước 21, tuần 8. Cùng ask-only, ngưỡng gốc so với đúng một chính sách theo giờ.
So riêng eval, đoạn trước và sau giờ 26. Các phần đã được xem từ các bước trước.
Mục tiêu trên eval: giảm FP/giờ xuống 25, recall >= 98%, F1 >= 0,965.
Đối chứng nhãn trễ hoặc sai, không chọn lại tham số theo kết quả các phần này.
"""
import argparse

import numpy as np
import pandas as pd

from src.adaptive_threshold import AdaptiveThreshold
from src.config import load_config
from src.ensemble import load_seed_models
from src.hybrid_detect import ops_metrics
from src.stream_compare import Stream, pair_triggers
from src.stream_grouping import grouped, replay
from src.time_split import subset_hours
from src.utils import ensure_dir, load_json, run_metadata, save_json


def run(cfg):
    st = cfg["streaming"]
    if cfg["split"]["strategy"] != "chronological" or st["tune_mode"] != "earliest":
        raise ValueError("Cần chia theo thời gian và tune earliest")
    root = cfg["paths"]["results_dir"]
    out = ensure_dir(root / "week8")
    chosen = load_json(root / "stream" / "compare.json")["chosen"]
    s = Stream(cfg)
    lock = s.lock_hour * 3600
    late = s.t0 > st["holdout_hour"] * 3600
    masks = {"eval": s.is_eval, "develop": s.is_eval & ~late, "holdout": s.is_eval & late}
    hours = {k: subset_hours(s.t0, m) for k, m in masks.items()}
    unseen = s.rare_times(0)
    models, _ = load_seed_models(cfg, "cpu")
    single = models[cfg["robustness"]["seeds"].index(cfg["seed"])]
    primary = st["label_delays_sec"][0]
    scenarios = [(d, 0) for d in st["label_delays_sec"]] + [(primary, f) for f in st["label_flips"]]
    rows, updates, checks = [], [], {}
    for source, score, active in [(f'seed{cfg["seed"]}', "single", [single]), ("ensemble", "mixed", models)]:
        params = chosen[source]["mixed"]
        base = params["threshold"]
        prob, _, _ = s.lstm(active)
        scores = s.surprisal(prob, params["eps"])
        triggers = pair_triggers(s, scores > base)
        comp = s.completion(params["m"])
        for delay, flip in scenarios:
            policy = AdaptiveThreshold(cfg, base, lock)
            fixed, asked = grouped(s, triggers, unseen, comp, delay, flip, cfg, probe=True, hold=False)
            result, questions = grouped(s, triggers, unseen, comp, delay, flip, cfg, probe=True, hold=False,
                                        adaptive=policy, pair_scores=scores)
            policy.advance(s.stream_end)
            info = dict(source=source, delay=delay, flip=flip, base=base)
            updates.extend(dict(**info, **event) for event in policy.log)
            for mode, alerts, n in [("fixed", fixed, asked), ("adaptive", result, questions)]:
                for subset, mask in masks.items():
                    if not mask.any():
                        continue
                    positives = mask & (s.y == 1)
                    lost = positives & np.isfinite(fixed) & ~np.isfinite(alerts)
                    delayed = positives & np.isfinite(alerts) & (alerts > fixed)
                    rows.append(dict(**info, mode=mode, subset=subset, asked_whole_stream=n,
                                     lost_tp=int(lost.sum()), delayed_tp=int(delayed.sum()),
                                     **ops_metrics(s.y[mask], alerts[mask], s.t0[mask], hours[subset])))
            if delay == primary and flip == 0:
                reference = result, questions, policy
                print(source, "Số quyết định bị lọc:", policy.filtered, "Ngưỡng:",
                      sorted({x["threshold"] for x in policy.log}), flush=True)
        ref, n, history = reference
        stream_policy = AdaptiveThreshold(cfg, base, lock)
        online, count = replay(s, cfg, score, hold=False, adaptive=stream_policy)
        stream_policy.advance(s.stream_end)
        diff = int((online != ref).sum())
        checks[source] = dict(different_blocks=diff, asked=count, same_schedule=stream_policy.log == history.log,
                              filtered_decisions=history.filtered)
        if diff or count != n or stream_policy.log != history.log:
            raise AssertionError(f"{source} không trùng phát lại: {checks[source]}")
    pd.DataFrame(rows).to_csv(out / "adaptive.csv", index=False)
    pd.DataFrame(updates).to_csv(out / "adaptive_thresholds.csv", index=False)
    save_json(dict(meta=run_metadata(cfg), blocks=s.n, lock_hour=s.lock_hour, checks=checks), out / "adaptive.json")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", default="configs/config.yaml")
    run(load_config(parser.parse_args().config))
