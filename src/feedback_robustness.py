"""
BƯỚC 23 (tuần 9) — Cơ chế hỏi theo mẫu log mới có đứng vững khi đổi mốc thời gian và khi người vận hành trả lời sai không (BGL).

Cơ chế lấy nguyên từ bước 17 (src/feedback_novelty.py): khoá "mẫu", trễ 24 giờ, có gộp cảnh báo trong lúc chờ trả lời.

ĐÃ BIẾT TRƯỚC KHI VIẾT GIAO THỨC (16/12/2026): luật hiếm đã được thử thăm dò trên cả hai phần (F1 tăng ở 16/16 lượt; câu trả lời sai
  5% làm F1 toàn hệ thống giảm từ 0,960 xuống trung vị 0,856; hỏi xác nhận đưa về 0,958). Markov và DeepLog chưa chạy. Vì vậy số của
  luật hiếm là mô tả, hai tiêu chí dưới đây là phép kiểm cho Markov và DeepLog. Dữ liệu BGL đã được dùng từ tuần 6.

GIAO THỨC
  A. Cuốn chiếu: 8 mốc c = 20%, 30%, ..., 90% số chuỗi. Train = chuỗi Normal trong [0; c − 10%), tune = 10% kế tiếp, eval = 10% sau mốc.
     Mỗi lượt train lại DeepLog (5 seed). Ba chế độ: không hỏi / hỏi / hỏi + gộp; mỗi chế độ tự chọn (eps, ngưỡng) theo F1 trên tune.
     Mọi cấu hình hoà trên tune đều được chấm trên eval, báo trung vị và khoảng (quy tắc tuần 8).
  B. Câu trả lời sai: cấu hình chính của bước 17 (40/10/50), eps và ngưỡng chọn với câu trả lời đúng. Mỗi câu trả lời sai độc lập với xác
     suất p. "Hỏi một lần" so với "xác nhận": hai người trả lời, khác nhau thì thêm người thứ ba (hỏi song song, cùng độ trễ).
     `shared`: xác suất người thứ hai và thứ ba lặp lại câu trả lời của người đầu, để đo khi sai sót không độc lập.
     Kèm một dòng: trả lời theo nhãn của cả chuỗi 100 dòng thay vì theo dòng log mang mẫu.
TIÊU CHÍ (xét riêng Markov và DeepLog)
  (A) đạt nếu F1 hỏi + gộp > F1 không hỏi ở ít nhất 7/8 lượt, ở cả hai cách gom (kiểm định dấu một phía, p = 0,035).
  (B) đạt nếu ở p = 5%, sai độc lập, trung vị F1 khi xác nhận thấp hơn F1 khi trả lời đúng không quá 0,02, và phân vị 5 cao hơn hỏi
      một lần, ở cả hai cách gom.

Chạy: python -m src.feedback_robustness --config configs/config_bgl.yaml
"""
import argparse

import numpy as np
import pandas as pd

from src.config import load_config
from src.feedback_novelty import Data, f1_of, load_bgl, position_models, position_scores, select_on_hist, simulate, thresholds
from src.utils import ensure_dir, get_logger, run_metadata, save_json

logger = get_logger(__name__)
DAY = 86400.0
MODES = {"không hỏi": (False, False), "hỏi": (True, False), "hỏi + gộp": (True, True)}  # (phản hồi, gộp)


class Operator:
    """Người vận hành trả lời sai với xác suất `p`. confirm: hỏi hai người, khác nhau thì hỏi người thứ ba."""

    def __init__(self, p: float, confirm: bool, shared: float, rng):
        self.p, self.confirm, self.shared, self.rng = p, confirm, shared, rng

    def __call__(self, bad: bool) -> tuple[bool, int]:
        first = self.rng.random() < self.p
        if not self.confirm:
            return bad != first, 1
        other = lambda: first if self.rng.random() < self.shared else self.rng.random() < self.p
        if other() == first:
            return bad != first, 2
        return bad != other(), 3


def rolling_split(d: Data, cut: float, width: float, max_train: int) -> None:
    """Đặt lại train / tune / eval của `d` quanh mốc `cut` (chuỗi đã sắp theo lúc kết thúc nên tune kết thúc trước eval)."""
    n = len(d.seqs)
    a, b, c = (round(n * x) for x in (cut - width, cut, cut + width))
    normal = np.flatnonzero(d.y[:a] == 0)
    d.train = normal[np.unique(np.linspace(0, len(normal) - 1, min(max_train, len(normal))).astype(int))]
    d.hist, d.ev = np.zeros(n, bool), np.zeros(n, bool)
    d.hist[a:b], d.ev[b:c] = True, True


def part(d: Data, f: np.ndarray, keep: np.ndarray) -> tuple[Data, np.ndarray]:
    """Dữ liệu và điểm chỉ của các chuỗi `keep`, để mô phỏng không phải quét phần không dùng."""
    ix = np.flatnonzero(keep)
    labels = None if d.line_labels is None else [d.line_labels[i] for i in ix]
    sub = Data(d.name, [d.seqs[i] for i in ix], d.y[ix], d.end[ix], np.array([], int), d.hist[ix], d.ev[ix], line_labels=labels)
    return sub, np.concatenate([f[d.off[i] : d.off[i + 1]] for i in ix])


def distinct(f: np.ndarray, ths: list[float]) -> dict[int, list[float]]:
    """Gom các ngưỡng đánh dấu cùng tập vị trí (tập lồng nhau nên chỉ cần so số vị trí)."""
    s, out = np.sort(f), {}
    for t in ths:
        out.setdefault(len(s) - int(np.searchsorted(s, t, side="left")), []).append(t)
    return out


def rolling_fold(d: Data, candidates: list) -> list[dict]:
    """candidates: [(điểm từng vị trí, các ngưỡng)], mỗi phần tử một eps. Trả về một dòng cho mỗi chế độ."""
    subs = [(part(d, f, d.hist), part(d, f, d.hist | d.ev), ths) for f, ths in candidates]
    rows = []
    for mode, (ask, hold) in MODES.items():
        run = lambda x, g, t: simulate(x, g, t, "mẫu", DAY, ask, hold=hold)
        scored = []
        for j, ((h, fh), _, ths) in enumerate(subs):
            for group in distinct(fh, ths).values():
                scored.append((f1_of(run(h, fh, group[0])[0], h.y)[0], j, group))
        best, res = max(x[0] for x in scored), []
        for value, j, group in scored:
            if value < best:
                continue
            x, g = subs[j][1]
            for same in distinct(g, group).values():
                alert, asked, _ = run(x, g, same[0])
                res += [(*f1_of(alert[x.ev], x.y[x.ev]), int(asked[x.ev].sum()) if ask else 0)] * len(same)
        res = np.array(res, float)
        f1, fp, fn, asked = np.median(res, 0)
        rows.append({"mode": mode, "F1": f1, "F1_low": res[:, 0].min(), "F1_high": res[:, 0].max(), "FP": fp, "FN": fn,
                     "asked": asked, "configs": len(res), "F1_tune": best})
    return rows


def rolling(cfg, kind: str) -> list[dict]:
    r, d, rows = cfg["robust"], load_bgl(cfg, kind), []
    for cut in r["cuts"]:
        rolling_split(d, cut, r["width"], cfg["bgl"]["max_train_sequences"])
        pm = position_models(d, cfg)
        for name in r["methods"]:
            eps = [None] if name == "luật hiếm" else cfg["feedback"]["mix_eps"]
            scores = [pm.rare if e is None else pm.expand(pm.surprise(pm.probs[name], e)) for e in eps]
            for row in rolling_fold(d, [(f, thresholds(d, f, name)) for f in scores]):
                rows.append({"kind": kind, "cut": cut, "method": name, "n_train": len(d.train), "n_anomaly": int(d.y[d.ev].sum()), **row})
        logger.info("%s mốc %.0f%%: %s", kind, 100 * cut, [(x["method"], x["mode"], round(x["F1"], 3)) for x in rows[-3 * len(r["methods"]):]])
    return rows


def wrong_answers(cfg, kind: str) -> list[dict]:
    r, d, rows = cfg["robust"], load_bgl(cfg, kind), []
    scores, _ = position_scores(d, cfg)
    for name in r["methods"]:
        f = scores[name]
        th = select_on_hist(d, f, thresholds(d, f, name), "mẫu", DAY, True)
        x, g = part(d, f, d.hist | d.ev)

        def add(answer, p, confirm, shared, draws):
            res = []
            for s in range(draws):
                op = Operator(p, confirm, shared, np.random.default_rng(cfg["seed"] + s))
                alert, asked, _ = simulate(x, g, th, "mẫu", DAY, True, hold=True, operator=op)
                res.append((f1_of(alert[x.ev], x.y[x.ev])[0], asked.sum()))
            v, q = np.array(res, float).T
            rows.append({"kind": kind, "method": name, "answer": answer, "p": p, "confirm": confirm, "shared": shared, "draws": draws,
                         "F1": np.median(v), "F1_p5": np.percentile(v, 5), "F1_min": v.min(), "asked_total": q.mean()})

        add("dòng", 0, False, 0, 1)
        for p in r["error_rates"]:
            add("dòng", p, False, 0, r["draws"])
            for shared in r["shared"]:
                add("dòng", p, True, shared, r["draws"])
        x.line_labels = None
        add("chuỗi", 0, False, 0, 1)
        logger.info("%s %s: câu trả lời sai xong", kind, name)
    return rows


def verdict(roll: pd.DataFrame, wrong: pd.DataFrame) -> dict:
    """Kết quả hai tiêu chí trong docstring, cho từng phương pháp và cách gom."""
    out = {}
    for (name, kind), g in roll.groupby(["method", "kind"], sort=False):
        t = g.pivot(index="cut", columns="mode", values="F1")
        up = int((t["hỏi + gộp"] > t["không hỏi"]).sum())
        w = wrong[(wrong.method == name) & (wrong.kind == kind) & (wrong.answer == "dòng")]
        right = float(w[w.p == 0].F1.iloc[0])
        once = w[(w.p == 0.05) & ~w.confirm].iloc[0]
        twice = w[(w.p == 0.05) & w.confirm & (w.shared == 0)].iloc[0]
        out.setdefault(name, {})[kind] = {
            "folds_up": up, "folds": len(t), "A": up >= 7,
            "F1_correct": right, "F1_once": once.F1, "F1_confirm": twice.F1, "p5_once": once.F1_p5, "p5_confirm": twice.F1_p5,
            "B": bool(right - twice.F1 <= 0.02 and twice.F1_p5 > once.F1_p5)}
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="configs/config_bgl.yaml")
    cfg = load_config(ap.parse_args().config)
    out = ensure_dir(cfg["paths"]["results_dir"])
    wrong = pd.DataFrame([r for kind in ("global", "node") for r in wrong_answers(cfg, kind)])
    wrong.to_csv(out / "robust_answers.csv", index=False)
    roll = pd.DataFrame([r for kind in ("global", "node") for r in rolling(cfg, kind)])
    roll.to_csv(out / "robust_rolling.csv", index=False)
    result = verdict(roll, wrong)
    save_json({"meta": run_metadata(cfg), "verdict": result}, out / "robust.json")
    logger.info("Kết luận: %s", result)


if __name__ == "__main__":
    main()
