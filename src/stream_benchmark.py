"""Đo từng bộ phát hiện trong tiến trình riêng, cùng luồng đã parse, không phản hồi."""
import argparse
import resource
import sys
import time

import numpy as np
import pandas as pd

from src.config import load_config
from src.hybrid_detect import ops_metrics
from src.model_selection import load_test_with_tune_mask
from src.stream_demo import build_detector, by_second, replay_order
from src.utils import run_metadata, save_json


def benchmark(cfg, score):
    paths, settings = cfg["paths"], cfg["week8"]
    detector, params = build_detector(cfg, score)
    test, _, mask, _ = load_test_with_tune_mask(cfg, cfg["streaming"]["tune_mode"])
    times = pd.read_pickle(paths["block_context"]).set_index("BlockId").EventTimes.loc[test.BlockId]
    stream = replay_order(times, test.EventSequence)
    first = np.full(len(test), np.inf)
    start = time.perf_counter()
    for second, batch in by_second(*stream):
        for alert in detector.process(second, batch):
            if alert.first:
                first[alert.block] = alert.time
    for alert in detector.finish(float(stream[2][-1])):
        if alert.first:
            first[alert.block] = alert.time
    elapsed = time.perf_counter() - start
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * (1 if sys.platform == "darwin" else 1024)
    metrics = ops_metrics(test.Label.to_numpy()[mask], first[mask], times.map(lambda t: t[0]).to_numpy()[mask],
                          test.attrs["split"]["eval"]["hours"])
    result = dict(score=score, params=params, events=detector.events, seconds=elapsed, peak_rss_bytes=peak,
                  events_per_second=detector.events / elapsed, **metrics)
    scorer = detector.scorer
    if scorer:
        windows = list(scorer.cache)[:settings["cold_windows"]]
        size = settings["cold_batch"]
        start = time.perf_counter()
        for i in range(0, len(windows), size):
            scorer._score(windows[i:i + size])
        result.update(cache_hit_rate=1 - scorer.misses / max(1, scorer.requests),
                      cold_windows=len(windows), windows_per_second_no_cache=len(windows)/(time.perf_counter()-start))
    print(result, flush=True)
    save_json(dict(meta=run_metadata(cfg), **result), paths["results_dir"] / "week8" / f"bench_{score}.json")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", default="configs/config.yaml")
    parser.add_argument("--score", required=True, choices=["mixed", "single", "rare"])
    args = parser.parse_args()
    benchmark(load_config(args.config), args.score)
