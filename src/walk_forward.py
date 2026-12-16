"""Tuần 8. Học lại trên mẫu Normal từ lịch sử mở rộng, chấm theo giờ bắt đầu block.
Train + val kết thúc trước tune. Tune nằm trọn trong cửa sổ trước test. Một
block chỉ làm test một lần, theo dõi tới cuối log kể cả khi qua mốc tiếp.
Chạy bước train và evaluate tách rời để có thể chấm lại cùng checkpoint.
"""
import argparse
import hashlib

import numpy as np
import pandas as pd

from src.config import load_config
from src.seed_study import run_step, write_config
from src.utils import ensure_dir, get_logger, load_json, run_metadata, save_json

logger = get_logger(__name__)


def windows(cfg, end):
    settings = cfg["week8"]["walk_forward"]
    starts = np.asarray(settings["test_start_hours"], dtype=float) * 3600
    span = settings["tune_hours"] * 3600
    if not len(starts) or span <= 0 or starts[0] <= span or not np.all(np.diff(np.r_[starts, end]) > 0):
        raise ValueError("Mốc kiểm tra cần tăng dần, sau thời gian tune và trước cuối log")
    for i, start in enumerate(starts):
        yield i + 1, start - span, start, starts[i+1] if i+1 < len(starts) else end


def split_fold(frame, cfg, left, start, stop):
    pool = frame.loc[(frame.end < left) & (frame.Label == 0)]
    n = cfg["week8"]["walk_forward"]["normal_budget"]
    if not 2 <= n <= len(pool):
        raise ValueError(f"Không đủ Normal đã kết thúc trước giờ {left/3600:g} cho ngân sách {n}")
    learn = pool.sample(n=n, random_state=cfg["seed"]).sort_values("end", kind="stable")
    nval = max(1, round(n * cfg["split"]["val_ratio"]))
    tune = frame.loc[(frame.begin >= left) & (frame.end < start)]
    test = frame.loc[(frame.begin >= start) & (frame.begin < stop)]
    if tune.Label.nunique() != 2 or test.empty or nval >= n:
        raise ValueError(f"Cửa sổ giờ {start/3600:g} thiếu train, test hoặc một trong hai nhãn tune")
    return learn.iloc[:-nval], learn.iloc[-nval:], tune, test, len(pool)


def data(cfg):
    paths = cfg["paths"]
    sessions = pd.read_pickle(paths["sessions"])
    times = pd.read_pickle(paths["block_context"])[["BlockId", "EventTimes"]]
    frame = sessions.merge(times, on="BlockId", how="left", validate="one_to_one")
    frame["begin"] = frame.EventTimes.map(lambda t: float(t[0]))
    frame["end"] = frame.EventTimes.map(lambda t: float(t[-1]))
    return frame.sort_values("begin", kind="stable").reset_index(drop=True)


def signature(train, val, cfg):
    h = hashlib.sha256()
    for part in (train, val):
        h.update(str(len(part)).encode())
        for block, seq in zip(part.BlockId, part.EventSequence):
            h.update(repr((block, seq)).encode())
    h.update(repr((cfg["seed"], cfg["model"], cfg["train"], load_json(cfg["paths"]["event_index"]))).encode())
    return h.hexdigest()


def prepare(cfg, train, val, folder, name):
    columns = ["BlockId", "Label", "EventSequence", "StartTime"]
    split_dir = ensure_dir(folder / "splits")
    for key, part in (("train", train), ("val", val)):
        part[columns].reset_index(drop=True).to_pickle(split_dir / f"{key}.pkl")
    local_cfg = {**cfg, "paths": {**cfg["paths"], "splits_dir": split_dir}}
    model_dir = cfg["paths"]["model_dir"] / "week8" / "walk_forward" / name
    path = write_config(local_cfg, cfg["seed"], "earliest", model_dir, folder)
    (folder / "trained.json").unlink(missing_ok=True)
    run_step("src.train", path)
    save_json({"signature": signature(train, val, cfg)}, folder / "trained.json")


def run(cfg, stage):
    frame = data(cfg)
    out = ensure_dir(cfg["paths"]["results_dir"] / "week8" / "walk_forward")
    plans, results = [], []
    frozen = None
    for number, left, start, stop in windows(cfg, frame.end.max() + 1):
        name = f"fold{number}"
        folder = ensure_dir(out / name)
        train, val, tune, test, available = split_fold(frame, cfg, left, start, stop)
        plan = dict(fold=number, tune_start=left/3600, test_start=start/3600, test_stop=stop/3600,
                    available=available, train=len(train), val=len(val), learn_end=val.end.max()/3600,
                    tune=len(tune), tune_anomalies=int(tune.Label.sum()), tune_end=tune.end.max()/3600,
                    test=len(test), test_anomalies=int(test.Label.sum()))
        for key, cohort in (("tune", tune), ("test", test)):
            anomalous = cohort.loc[cohort.Label == 1, "EventSequence"]
            plan[key + "_scorable_anomalies"] = int((anomalous.map(len) > cfg["model"]["window_size"]).sum())
        logger.info("%s", plan)
        plans.append(plan)
        if stage in ("train", "all"):
            prepare(cfg, train, val, folder, name)
        if stage in ("evaluate", "all"):
            if signature(train, val, cfg) != load_json(folder / "trained.json")["signature"]:
                raise ValueError(f"{name} thay đổi dữ liệu hoặc cấu hình, cần train lại")
            from src.walk_ablation import evaluate
            rows, frozen = evaluate(cfg, name, plan, train, val, tune, test, frame.end.max(), frozen)
            results.extend(rows)
    pd.DataFrame(plans).to_csv(out / "folds.csv", index=False)
    if results:
        from src.walk_ablation import summarize
        summarize(pd.DataFrame(results), out)
        save_json(dict(meta=run_metadata(cfg), folds=plans), out / "meta.json")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", default="configs/config.yaml")
    parser.add_argument("--stage", choices=["train", "evaluate", "all"], default="all")
    args = parser.parse_args()
    run(load_config(args.config), args.stage)
