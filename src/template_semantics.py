"""
BƯỚC 24c (tuần 9) — Mô hình ngôn ngữ có đoán trước được câu trả lời cho mẫu log mới không.

Khi một mẫu xuất hiện lần đầu, học một bộ phân loại tuyến tính từ các câu trả lời ĐÃ VỀ (mẫu cũ hơn ít nhất 24 giờ) rồi chấm mẫu mới.
So biểu diễn học sâu (all-mpnet-base-v2, không tinh chỉnh) với TF-IDF n-gram ký tự, cùng bộ phân loại, cùng dữ liệu.

GIAO THỨC (viết ngày 16/12/2026, trước khi xem nhãn của Liberty, Spirit, Thunderbird)
  - Trên BGL đã thấy: mpnet AUC 0,896, TF-IDF ký tự 0,840, all-MiniLM-L6-v2 0,830 (mẫu xuất hiện sau 40% dòng). mpnet được chọn ở đây.
  - H4: trên ba log mới gộp lại, AUC trung bình theo log của mpnet cao hơn TF-IDF ký tự, KTC 95% bootstrap theo mẫu không chứa 0.
    Log có dưới 5 mẫu xấu sau 40% dòng không tính được AUC ổn định nên chỉ mô tả, không gộp.

Cần thêm thư viện sentence-transformers. Chạy: python -m src.template_semantics --config configs/config_hpc.yaml
"""
import argparse
import re

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score

from src.config import load_config
from src.utils import ensure_dir, get_logger, run_metadata, save_json

logger = get_logger(__name__)
DEEP, COUNT = "all-mpnet-base-v2", "TF-IDF ký tự"


def first_seen(L: dict, templates: pd.DataFrame) -> pd.DataFrame:
    """Mỗi mẫu một dòng theo thứ tự xuất hiện: văn bản đã bỏ biến, thời điểm, nhãn của dòng đầu tiên (= câu trả lời khi hỏi)."""
    text = templates.set_index("id").template
    ids, first = np.unique(L["key"], return_index=True)
    o = np.argsort(first)
    clean = [re.sub(r"<[^>]*>", " ", text[i]).strip() if isinstance(text[i], str) else "" for i in ids[o]]
    return pd.DataFrame({"text": [c or "empty message" for c in clean], "t": L["t"][first[o]], "bad": L["y"][first[o]], "line": first[o]})


def online_scores(x: np.ndarray, m: pd.DataFrame, start: int, delay: float) -> np.ndarray:
    """Điểm của mẫu thứ i >= start từ bộ phân loại chỉ học các mẫu có câu trả lời trước khi mẫu i xuất hiện; NaN nếu chưa đủ dữ liệu."""
    t, bad, out, cache = m.t.to_numpy(), m.bad.to_numpy(), np.full(len(m), np.nan), {}
    for i in range(start, len(m)):
        known = np.flatnonzero(t[:i] + delay <= t[i])
        if len(known) < 10 or len(set(bad[known])) < 2:
            continue
        tag = known.tobytes()
        if tag not in cache:
            cache = {tag: LogisticRegression(C=10, class_weight="balanced", max_iter=2000).fit(x[known], bad[known])}
        out[i] = cache[tag].predict_proba(x[i : i + 1])[0, 1]
    return out


def main() -> None:
    from sentence_transformers import SentenceTransformer

    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="configs/config_hpc.yaml")
    cfg = load_config(ap.parse_args().config)
    P, rng, rows, pooled = cfg["paths"], np.random.default_rng(cfg["seed"]), [], []
    net = SentenceTransformer("sentence-transformers/" + DEEP, device="cpu")
    for name in ["BGL", *cfg["hpc"]["systems"]]:
        bgl = name == "BGL"
        L = dict(np.load(P["bgl_interim"] / "lines.npz" if bgl else P["hpc_interim"] / f"{name}.npz"))
        m = first_seen(L, pd.read_csv(P["bgl_interim"] / "templates.csv" if bgl else P["hpc_interim"] / f"{name}_templates.csv"))
        start = int((m.line < 0.4 * len(L["key"])).sum())
        # TF-IDF chỉ học từ vựng trên các mẫu trước mốc 40% dòng
        tfidf = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), sublinear_tf=True).fit(m.text[:start])
        s = {COUNT: online_scores(tfidf.transform(m.text).toarray(), m, start, cfg["adaptive"]["delay_sec"]),
             DEEP: online_scores(net.encode(m.text.tolist(), normalize_embeddings=True), m, start, cfg["adaptive"]["delay_sec"])}
        ok = np.flatnonzero(~np.isnan(s[DEEP]))
        y = m.bad.to_numpy()[ok]
        row = {"system": name, "templates": len(m), "scored": len(ok), "bad": int(y.sum())}
        if 0 < y.sum() < len(y):
            row |= {k: roc_auc_score(y, v[ok]) for k, v in s.items()}
            if not bgl and y.sum() >= 5:
                pooled.append((y, s[DEEP][ok], s[COUNT][ok]))
        rows.append(row)
        logger.info("%s", row)
    diff = []
    for _ in range(2000 if pooled else 0):
        one = []
        for y, a, b in pooled:
            j = np.r_[rng.choice(np.flatnonzero(y == 1), int(y.sum())), rng.choice(np.flatnonzero(y == 0), int((y == 0).sum()))]
            one.append(roc_auc_score(y[j], a[j]) - roc_auc_score(y[j], b[j]))
        diff.append(np.mean(one))
    ci = [float(np.percentile(diff, q)) for q in (2.5, 50, 97.5)] if diff else None
    out = ensure_dir(P["results_dir"])
    save_json({"meta": run_metadata(cfg), "rows": rows, "pooled_systems": len(pooled), "auc_diff_ci": ci, "H4": bool(ci and ci[0] > 0)}, out / "semantics.json")
    logger.info("H4: hiệu AUC %s", ci)


if __name__ == "__main__":
    main()
