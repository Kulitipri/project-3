"""
BƯỚC 24b (tuần 9) — Kiểm tra cuối cơ chế hỏi có độ mịn tự điều chỉnh trên ba log chưa từng dùng: Liberty, Spirit, Thunderbird.

Cơ chế (src/adaptive_questions.py) và hai tham số của nó (hỏi 2 người lần đầu, hỏi lại khi gấp 10 lần) được chọn trên BGL và HDFS.
GIAO THỨC VÀ GIẢ THUYẾT (viết ngày 16/12/2026, trước khi xem nhãn hay kết quả của ba log)
  - Chia 40/10/50 theo thời gian, hai cách gom (cửa sổ 100 dòng toàn hệ thống; theo máy), trễ trả lời 24 giờ. 3 log × 2 cách gom = 6 ô.
  - Bộ phát hiện: luật hiếm, Markov bậc 2, DeepLog ghép 5 seed. Eps và ngưỡng chọn trên tune như bước 17. Ngưỡng khi có hỏi chọn theo
    cơ chế cũ (hỏi một lần + gộp) và dùng chung cho mọi cơ chế, nên không ưu tiên cơ chế mới.
  - Cơ chế: không hỏi; hỏi một lần (bước 17); hỏi xác nhận (bước 23); tự điều chỉnh.
  H1 tự điều chỉnh có ích: F1 cao hơn không hỏi, KTC 95% bootstrap theo ngày không chứa 0, ở ít nhất 5/6 ô, cho từng bộ phát hiện.
  H2 bền hơn khi trả lời sai (5% sai, 50% lặp lại khi hỏi lại cùng trường hợp): phân vị 5 của F1 không thấp hơn hỏi xác nhận, và trung
     vị không thấp hơn quá 0,01, ở ít nhất 5/6 ô, cho từng bộ phát hiện.
  H3 không mất gì khi trả lời đúng: F1 không thấp hơn hỏi một lần quá 0,01 ở ít nhất 5/6 ô, cho từng bộ phát hiện.
  Hiệu DeepLog − luật hiếm và DeepLog − Markov được báo kèm KTC, không đặt giả thuyết.
  Mọi kết quả đều được báo, kể cả giả thuyết không đạt. BGL và HDFS chạy cùng mã để đối chiếu, ghi role = "phát triển".

Chạy: python -m src.hpc_compare --config configs/config_hpc.yaml
"""
import argparse

import numpy as np
import pandas as pd

from src.adaptive_questions import AdaptiveQuestions, People
from src.bgl_prepare import make_sequences
from src.config import load_config
from src.feedback_novelty import best_threshold_exact, day_bootstrap, f1_of, line_data, load_hdfs, position_scores, select_on_hist, seq_max, simulate, thresholds
from src.feedback_robustness import Operator
from src.utils import ensure_dir, get_logger, run_metadata, save_json

logger = get_logger(__name__)
METHODS = ["luật hiếm", "Markov 2", "DeepLog (5 seed)"]
ASKING = ["hỏi một lần", "hỏi xác nhận", "tự điều chỉnh"]


def load(cfg, system: str, kind: str):
    """(Data, mã nội dung theo chuỗi hoặc None, độ trễ, khoá của cơ chế cũ)."""
    a = cfg["adaptive"]
    if system == "HDFS":
        return load_hdfs(), None, 3600, "bộ mẫu"
    if system == "BGL":
        L = dict(np.load(cfg["paths"]["bgl_interim"] / "lines.npz"))
        L["content"] = np.load(cfg["paths"]["hpc_interim"] / "bgl_content.npy")
    else:
        L = dict(np.load(cfg["paths"]["hpc_interim"] / f"{system}.npz"))
    content = [r[0] for r in make_sequences(L["t"], L["node"], L["content"], L["y"], kind, cfg["bgl"])]
    return line_data(system, L, kind, cfg["bgl"]), content, a["delay_sec"], "mẫu"


def run_mechanism(name, d, f, th, key, delay, content, a, p, shared, seed):
    if name == "tự điều chỉnh":
        return AdaptiveQuestions(d, f, th, delay, People(p, shared, seed), a["first"], a["base"], content).run()
    op = Operator(p, name == "hỏi xác nhận", shared, np.random.default_rng(seed))
    return simulate(d, f, th, key, delay, True, hold=True, operator=op)


def cell(cfg, system: str, kind: str) -> tuple[list[dict], dict]:
    a = cfg["adaptive"]
    d, content, delay, key = load(cfg, system, kind)
    scores, eps = position_scores(d, cfg)
    always = d.always if d.always is not None else np.zeros(len(d.seqs), bool)
    days = np.ptp(d.end[d.ev]) / 86400
    rows, kept = [], {}
    info = {"system": system, "kind": kind, "role": "phát triển" if system in ("BGL", "HDFS") else "kiểm tra cuối",
            "n_eval": int(d.ev.sum()), "n_anomaly": int(d.y[d.ev].sum()), "days_eval": days}

    def measure(method, mechanism, results, p, shared):
        table = []
        for alert, asked, late in results:
            f1, fp, fn = f1_of(alert[d.ev], d.y[d.ev])
            tp = alert & d.ev & (d.y == 1)
            table.append((f1, fp, fn, asked[d.ev].sum(), (late[tp] > 0).mean() if tp.any() else 0))
        table = np.array(table, float)
        m = np.median(table, 0)
        rows.append({**info, "method": method, "mechanism": mechanism, "p": p, "shared": shared, "draws": len(table), "F1": m[0],
                     "F1_p5": np.percentile(table[:, 0], 5), "F1_min": table[:, 0].min(), "FP": m[1], "FN": m[2],
                     "asked_eval": m[3], "asked_per_day": m[3] / days, "TP_late_frac": m[4], "eps": eps.get(method)})

    for method in METHODS:
        f = scores[method]
        s = seq_max(d, f)
        base = best_threshold_exact(s[d.hist], always[d.hist], d.y[d.hist]) if method != "luật hiếm" else 0.5
        th = select_on_hist(d, f, thresholds(d, f, method), key, delay, True)
        none = ((s >= base) | always) & (d.hist | d.ev)
        kept[method, "không hỏi"] = none
        measure(method, "không hỏi", [(none, np.zeros(len(s), int), np.zeros(len(s)))], 0, 0)
        for mechanism in ASKING:
            run = lambda p, shared, seed: run_mechanism(mechanism, d, f, th, key, delay, content, a, p, shared, seed)
            right = run(0, 0, 0)
            kept[method, mechanism] = right[0]
            measure(method, mechanism, [right], 0, 0)
            for shared in a["shared"]:
                measure(method, mechanism, [run(a["error_rate"], shared, cfg["seed"] + i) for i in range(a["draws"])], a["error_rate"], shared)
        logger.info("%s %s %s xong", system, kind, method)
    new = "tự điều chỉnh"
    pairs = {f"{m}: tự điều chỉnh − {o}": (kept[m, new], kept[m, o]) for m in METHODS for o in ("không hỏi", "hỏi một lần")}
    pairs |= {f"{new}: DeepLog − {m}": (kept["DeepLog (5 seed)", new], kept[m, new]) for m in METHODS[:2]}
    pairs |= {f"không hỏi: DeepLog − {m}": (kept["DeepLog (5 seed)", "không hỏi"], kept[m, "không hỏi"]) for m in METHODS[:2]}
    return rows, day_bootstrap(d, pairs)


def verdict(t: pd.DataFrame, ci: dict) -> dict:
    """Số ô đạt của H1–H3 trên ba log kiểm tra cuối, theo từng bộ phát hiện."""
    t = t[t.role == "kiểm tra cuối"]
    out = {}
    for method, g in t.groupby("method", sort=False):
        wins = {"H1": 0, "H2": 0, "H3": 0}
        cells = list(g.groupby(["system", "kind"], sort=False))
        for (system, kind), c in cells:
            at = lambda mechanism, p, shared: c[(c.mechanism == mechanism) & (c.p == p) & (c.shared == shared)].iloc[0]
            right, noisy, confirm = at("tự điều chỉnh", 0, 0), at("tự điều chỉnh", 0.05, 0.5), at("hỏi xác nhận", 0.05, 0.5)
            wins["H1"] += ci[f"{system} {kind}"][f"{method}: tự điều chỉnh − không hỏi"][0] > 0
            wins["H2"] += bool(noisy.F1_p5 >= confirm.F1_p5 and noisy.F1 >= confirm.F1 - 0.01)
            wins["H3"] += bool(right.F1 >= at("hỏi một lần", 0, 0).F1 - 0.01)
        out[method] = {h: {"cells": int(w), "of": len(cells), "passed": bool(w >= 5)} for h, w in wins.items()}
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="configs/config_hpc.yaml")
    cfg = load_config(ap.parse_args().config)
    out = ensure_dir(cfg["paths"]["results_dir"])
    rows, ci = [], {}
    cells = [(s, k) for s in cfg["hpc"]["systems"] for k in ("global", "node")] + [("BGL", "global"), ("BGL", "node"), ("HDFS", "block")]
    for system, kind in cells:
        r, ci[f"{system} {kind}"] = cell(cfg, system, kind)
        rows += r
        pd.DataFrame(rows).to_csv(out / "compare.csv", index=False)
        save_json({"meta": run_metadata(cfg), "ci": ci}, out / "compare.json")
    result = verdict(pd.DataFrame(rows), ci)
    save_json({"meta": run_metadata(cfg), "ci": ci, "verdict": result}, out / "compare.json")
    logger.info("Kết luận: %s", result)


if __name__ == "__main__":
    main()
