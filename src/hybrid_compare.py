"""
BƯỚC 25 (tuần 9) — Chấm bộ ghép luật hiếm + mô hình chuỗi trên các đoạn log CHƯA DÙNG của Liberty, Spirit, Thunderbird.

Bộ ghép ở src/hybrid_questions.py, phát triển trên BGL, HDFS và ba đoạn đã dùng ở bước 24. Dữ liệu chấm: với mỗi log, tối đa 3 đoạn 10
triệu dòng kế tiếp thoả đúng quy tắc chọn đoạn của bước 24a. Mỗi đoạn train / tune / eval riêng (40/10/50), hai cách gom; một ô = đoạn × cách gom.
GIAO THỨC VÀ GIẢ THUYẾT (viết ngày 16/12/2026, trước khi đọc các đoạn này)
  SỬA TRƯỚC KHI CÓ KẾT QUẢ: ba đoạn Liberty kế tiếp chỉ dài 1,1–3,2 ngày, nên câu trả lời trễ 24 giờ hầu như không về kịp trong eval. Thêm
  điều kiện đoạn dài ít nhất 5 ngày cho cả ba log. Lúc sửa mới chỉ xem độ dài và số dòng cảnh báo của đoạn Liberty, chưa chấm gì.
  Chọn tham số chỉ trên tune của từng đoạn. Hiệu F1 trung bình qua các ô; KTC 95% bootstrap theo ĐOẠN (hai cách gom của một đoạn đi cùng nhau).
  G1 lặp lại kết quả bước 24: luật hiếm, hỏi tự điều chỉnh > không hỏi ở ít nhất 90% số ô.
  G2 ghép an toàn: DeepLog + luật hiếm không thấp hơn luật hiếm quá 0,005 ở ít nhất 90% số ô, và KTC của (ghép − DeepLog đứng riêng) > 0.
  G3 mô hình chuỗi có ích thêm: KTC của (DeepLog + luật hiếm − luật hiếm) > 0.
  G4 phần thêm đó thuộc về học sâu: KTC của (DeepLog + luật hiếm − Markov + luật hiếm) > 0.
  G5 khi KHÔNG có người vận hành, gom theo máy: KTC của (DeepLog − luật hiếm) > 0 (quan sát ở bước 24, nay thành giả thuyết).
  Mọi giả thuyết đều được báo, kể cả khi không đạt.

Chạy: python -m src.hpc_prepare --later && python -m src.hybrid_compare --config configs/config_hpc.yaml
"""
import argparse

import numpy as np
import pandas as pd

from src.adaptive_questions import AdaptiveQuestions, People
from src.config import load_config
from src.feedback_novelty import best_threshold_exact, f1_of, position_models, select_on_hist, seq_max, thresholds
from src.hpc_compare import load
from src.hybrid_questions import choose, hybrid_scores
from src.utils import ensure_dir, get_logger, load_json, run_metadata, save_json

logger = get_logger(__name__)
MODELS = {"Markov": "Markov 2", "DeepLog": "DeepLog (5 seed)"}


def alone(d, pm, name: str, eps_grid: list) -> tuple[np.ndarray, float]:
    """Mô hình đứng riêng: (điểm, ngưỡng không hỏi), eps chọn theo F1 không hỏi trên tune như position_scores."""
    best, none = None, np.zeros(int(d.hist.sum()), bool)
    for eps in eps_grid:
        f = pm.expand(pm.surprise(pm.probs[name], eps))
        s = seq_max(d, f)[d.hist]
        th = best_threshold_exact(s, none, d.y[d.hist])
        f1 = f1_of(s >= th, d.y[d.hist])[0]
        if best is None or f1 > best[0]:
            best = (f1, f, th)
    return best[1], best[2]


def cell(cfg, system: str, kind: str) -> list[dict]:
    a, grid = cfg["adaptive"], cfg["feedback"]["mix_eps"]
    d, content, delay, key = load(cfg, system, kind)
    pm = position_models(d, cfg)
    info = {"system": system.split("_")[0], "block": system, "kind": kind, "n_eval": int(d.ev.sum()), "n_anomaly": int(d.y[d.ev].sum()),
            "days_eval": float(np.ptp(d.end[d.ev]) / 86400)}
    rows = []

    def add(method, f, th, ask=True, **extra):
        if ask:
            alert, asked, late = AdaptiveQuestions(d, f, th, delay, People(), a["first"], a["base"], content).run()
        else:
            alert, asked, late = seq_max(d, f) >= th, np.zeros(len(d.seqs), int), np.zeros(len(d.seqs))
        f1, fp, fn = f1_of(alert[d.ev], d.y[d.ev])
        tp = alert & d.ev & (d.y == 1)
        rows.append({**info, "method": method, "ask": ask, "F1": f1, "FP": fp, "FN": fn, "asked_eval": int(asked[d.ev].sum()),
                     "TP_late_frac": float((late[tp] > 0).mean()) if tp.any() else 0.0, **extra})

    add("luật hiếm", pm.rare, 0.5, False)
    add("luật hiếm", pm.rare, 0.5)
    for short, name in MODELS.items():
        f, th = alone(d, pm, name, grid)
        add(short, f, th, False)
        add(short, f, select_on_hist(d, f, thresholds(d, f, name), key, delay, True))
        c = choose(d, pm, name, grid, delay, content, a["first"], a["base"])
        add(f"{short} + luật hiếm", hybrid_scores(pm, name, c), c["threshold"], eps=c["eps"], threshold=c["threshold"],
            tune_errors_off=c["off"]["errors"], tune_errors=c["errors"])
    logger.info("%s %s: %s", system, kind, [(r["method"], r["ask"], round(r["F1"], 4)) for r in rows])
    return rows


def mean_diff(t: pd.DataFrame, a: tuple, b: tuple, kind: str | None = None, draws: int = 5000) -> dict:
    """Hiệu F1 trung bình giữa (phương pháp, có hỏi) a và b, KTC 95% lấy mẫu lại theo đoạn."""
    t = t if kind is None else t[t.kind == kind]
    p = t.pivot(index=["block", "kind"], columns=["method", "ask"], values="F1")
    diff = p[a] - p[b]
    by = [g.to_numpy() for _, g in diff.groupby(level="block")]
    rng = np.random.default_rng(0)
    boot = [np.concatenate([by[i] for i in rng.integers(0, len(by), len(by))]).mean() for _ in range(draws)]
    return {"mean": float(diff.mean()), "ci": [float(x) for x in np.percentile(boot, [2.5, 97.5])], "up": int((diff > 1e-9).sum()),
            "down": int((diff < -1e-9).sum()), "cells": len(diff), "blocks": len(by), "worst": float(diff.min())}


def verdict(t: pd.DataFrame) -> dict:
    rare, deep, markov = ("luật hiếm", True), ("DeepLog + luật hiếm", True), ("Markov + luật hiếm", True)
    r = {"G1": mean_diff(t, rare, ("luật hiếm", False)), "G2": mean_diff(t, deep, ("DeepLog", True)), "G3": mean_diff(t, deep, rare),
         "G4": mean_diff(t, deep, markov), "G5": mean_diff(t, ("DeepLog", False), ("luật hiếm", False), "node")}
    p = t.pivot(index=["block", "kind"], columns=["method", "ask"], values="F1")
    safe = int((p[deep] >= p[rare] - 0.005).sum())
    r["G1"]["passed"] = r["G1"]["up"] >= 0.9 * len(p)
    r["G2"] |= {"safe_cells": safe, "passed": safe >= 0.9 * len(p) and r["G2"]["ci"][0] > 0}
    for g in ("G3", "G4", "G5"):
        r[g]["passed"] = r[g]["ci"][0] > 0
    return r


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="configs/config_hpc.yaml")
    ap.add_argument("--resume", action="store_true", help="giữ các ô đã có trong hybrid.csv, chỉ chạy ô còn thiếu")
    args = ap.parse_args()
    cfg = load_config(args.config)
    out, rows = ensure_dir(cfg["paths"]["results_dir"]), []
    if args.resume:
        rows = pd.read_csv(out / "hybrid.csv").to_dict("records")
    done = {(r["block"], r["kind"]) for r in rows}
    blocks = [b for s in load_json(cfg["paths"]["hpc_interim"] / "later_blocks.json").values() for b in s["blocks"]]
    for b in blocks:
        for kind in ("global", "node"):
            if (b, kind) in done:
                continue
            rows += cell(cfg, b, kind)
            pd.DataFrame(rows).to_csv(out / "hybrid.csv", index=False)
    result = verdict(pd.DataFrame(rows))
    save_json({"meta": run_metadata(cfg), "verdict": result}, out / "hybrid.json")
    logger.info("Kết luận: %s", result)


if __name__ == "__main__":
    main()
