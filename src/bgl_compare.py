"""
BƯỚC 16b — So sánh DeepLog với phép đếm trên BGL.

Câu hỏi: trần F1 ~0,93 trên HDFS (báo nhầm dồn vào phiên chứa sự kiện hiếm lúc train) là của riêng HDFS hay của cách làm?

GIAO THỨC CHỐT TRƯỚC KHI CHẠY (25/11/2026)
  - Chuỗi: "global" = 100 dòng liên tiếp của toàn hệ thống; "node" = phiên của một midplane (sửa từ "một node" trước khi chạy: chuỗi chỉ dài TB 3,3 dòng). Cả hai đều báo cáo.
  - Chia theo thời gian kết thúc chuỗi: 40% đầu -> train (chỉ chuỗi Normal, tối đa 20.000, lấy đều), 10% -> tune, 50% -> eval.
  - Ngưỡng chọn bằng F1 tốt nhất trên tune; báo thêm AP/AUC (không cần ngưỡng) và F1 nếu biết trước ngưỡng tốt nhất trên eval.
  - Đối chứng không học sâu: luật hiếm, Markov bậc 2, PCA, Isolation Forest. Học sâu: DeepLog cửa sổ 10, 5 seed.
  - Khoảng tin cậy hiệu AP (DeepLog trung bình 5 seed - đối chứng tốt nhất trên tune): bootstrap theo ngày, 1.000 lần.
TIÊU CHÍ KẾT LUẬN
  (a) trần là của HDFS      : DeepLog > đối chứng ở cả hai cách gom chuỗi, khoảng tin cậy không chứa 0;
  (b) trần là của cách làm  : DeepLog <= đối chứng VÀ >= 50% báo nhầm có mẫu hiếm (<= 5 chuỗi train);
  (c) không kết luận được   : các trường hợp còn lại.

Chạy: python -m src.bgl_prepare && python -m src.bgl_compare --config configs/config_bgl.yaml
"""
import argparse
from collections import Counter, defaultdict

import numpy as np
import pandas as pd
import torch
import torch.nn as nn
from sklearn.decomposition import PCA
from sklearn.ensemble import IsolationForest
from sklearn.metrics import average_precision_score, roc_auc_score

from src.bgl_prepare import make_sequences
from src.config import load_config
from src.model import DeepLog
from src.utils import ensure_dir, get_device, get_logger, run_metadata, save_json, set_seed

logger = get_logger(__name__)
RARE = 5  # mẫu có trong <= RARE chuỗi train = "hiếm" (cùng ngưỡng c đã chọn ở HDFS)


def best_threshold(s: np.ndarray, y: np.ndarray) -> tuple[float, float]:
    """(F1 tốt nhất, ngưỡng báo khi s >= ngưỡng); các điểm bằng nhau luôn đi cùng nhau."""
    o = np.argsort(-s, kind="stable")
    tp, fp = np.cumsum(y[o]), np.cumsum(1 - y[o])
    last = np.r_[s[o][1:] != s[o][:-1], True]
    f = np.where(last, 2 * tp / np.maximum(tp + fp + y.sum(), 1), -1)
    i = f.argmax()
    return float(f[i]), float(s[o][i])


def metrics(s, y, tune, ev, rare_flag) -> dict:
    """Chỉ số trên eval với ngưỡng chọn trên tune."""
    ft, th = best_threshold(s[tune], y[tune])
    a, b, yy = s[ev] >= th, s[ev], y[ev]
    tp, fp, fn = int((a & (yy == 1)).sum()), int((a & (yy == 0)).sum()), int((~a & (yy == 1)).sum())
    return {"AP": average_precision_score(yy, b), "AUC": roc_auc_score(yy, b), "F1_tune": ft, "F1": 2 * tp / max(2 * tp + fp + fn, 1),
            "F1_oracle": best_threshold(b, yy)[0], "FP": fp, "FN": fn,
            "FP_co_mau_hiem": float((a & (yy == 0) & rare_flag[ev]).sum() / max(fp, 1))}


def windows_of(seq: np.ndarray, w: int) -> np.ndarray:
    """(len, w+1): 10 sự kiện trước (đệm 0) và sự kiện cần đoán, cho mọi vị trí."""
    p = np.r_[np.zeros(w, dtype=np.int64), seq]
    return np.lib.stride_tricks.sliding_window_view(p, w + 1)


def lstm_positions(wins, tr_wins, vocab, cfg, seed, unseen):
    """Train DeepLog trên cửa sổ train, trả về (xác suất p, hạng) của sự kiện thật tại TỪNG vị trí."""
    set_seed(seed)
    dev, t, m = get_device(cfg["train"]["device"]), cfg["train"], cfg["model"]
    net = DeepLog(vocab, m["embedding_dim"], m["hidden_size"], m["num_layers"]).to(dev)
    opt = torch.optim.Adam(net.parameters(), lr=t["lr"])
    u, c = np.unique(tr_wins, axis=0, return_counts=True)
    prob = c / c.sum()
    for _ in range(4000):
        b = torch.tensor(u[np.random.choice(len(u), t["batch_size"], p=prob)], device=dev)
        loss = nn.functional.cross_entropy(net(b[:, :-1]), b[:, -1])
        opt.zero_grad(), loss.backward(), opt.step()
    net.eval()
    uw, inv = np.unique(wins, axis=0, return_inverse=True)
    inv = inv.ravel()
    p, rank = [], []
    with torch.no_grad():
        for i in range(0, len(uw), 8192):
            x = torch.tensor(uw[i : i + 8192], device=dev)
            q = net(x[:, :-1]).softmax(-1)
            tgt = q.gather(1, x[:, -1:])
            p.append(tgt[:, 0].cpu().numpy()), rank.append(((q > tgt).sum(1) + 1).cpu().numpy())
    p, rank = np.concatenate(p)[inv], np.concatenate(rank)[inv].astype(float)
    rank[wins[:, -1] == unseen] = vocab
    return p, rank


def mixed_surprise(p, targets, tr_targets, vocab):
    """-log của xác suất trộn 10% tần suất chung (cộng 0,1)."""
    uni = np.bincount(tr_targets, minlength=vocab) + 0.1
    uni = uni / uni.sum()
    return -np.log(0.9 * p + 0.1 * uni[targets] + 1e-12)


def lstm_scores(wins, owner, n, tr_wins, vocab, cfg, seed, unseen):
    """(max -log p trộn tần suất, max hạng) theo chuỗi."""
    p, rank = lstm_positions(wins, tr_wins, vocab, cfg, seed, unseen)
    sur = mixed_surprise(p, wins[:, -1], tr_wins[:, -1], vocab)
    a, b = np.full(n, -np.inf), np.full(n, -np.inf)
    np.maximum.at(a, owner, sur), np.maximum.at(b, owner, rank)
    return a, b


def markov_positions(seqs, train_idx, vocab, k=2):
    """-log p tại từng vị trí của Markov bậc k làm trơn Witten–Bell: danh sách mảng, mỗi chuỗi một mảng."""
    c = defaultdict(Counter)
    for i in train_idx:
        z = (0,) * k + tuple(seqs[i])
        for p in range(k, len(z)):
            for j in range(k + 1):
                c[z[p - j : p]][z[p]] += 1
    tot = {h: sum(v.values()) for h, v in c.items()}
    memo = {}

    def logp(h, e):
        key = (h, e)
        if key not in memo:
            p = 1 / vocab
            for j in range(k + 1):
                hh = h[k - j :]
                if hh in c:
                    t = len(c[hh])
                    p = (c[hh][e] + t * p) / (tot[hh] + t)
            memo[key] = -np.log(p)
        return memo[key]

    out = []
    for s in seqs:
        z = (0,) * k + tuple(s)
        out.append(np.array([logp(z[p - k : p], z[p]) for p in range(k, len(z))]))
    return out


def markov_scores(seqs, train_idx, vocab, k=2):
    """max -log p theo chuỗi."""
    return np.array([m.max() for m in markov_positions(seqs, train_idx, vocab, k)])


def run_kind(kind, lines, cfg, rows, extra):
    b, w = cfg["bgl"], cfg["model"]["window_size"]
    raw = make_sequences(lines["t"], lines["node"], lines["key"], lines["y"], kind, b)
    y = np.array([r[1] for r in raw])
    end = np.array([r[3] for r in raw])
    n = len(raw)
    i1, i2 = int(n * b["train_frac"]), int(n * (b["train_frac"] + b["tune_frac"]))
    tune, ev = np.zeros(n, bool), np.zeros(n, bool)
    tune[i1:i2], ev[i2:] = True, True
    nor = np.flatnonzero(y[:i1] == 0)
    tr = nor[np.unique(np.linspace(0, len(nor) - 1, min(b["max_train_sequences"], len(nor))).astype(int))]
    keys = np.unique(np.concatenate([raw[i][0] for i in tr]))
    vocab, unseen = len(keys) + 2, len(keys) + 1
    lut = np.full(int(lines["key"].max()) + 2, unseen)
    lut[keys] = np.arange(1, len(keys) + 1)
    seqs = [lut[r[0]] for r in raw]
    raw_rare = Counter(int(e) for i in tr for e in np.unique(raw[i][0]))
    rare_flag = np.array([any(raw_rare.get(int(e), 0) <= RARE for e in np.unique(r[0])) for r in raw])
    logger.info("%s: %d chuỗi | train %d Normal | tune %d (bt %.3f) | eval %d (bt %.3f) | mẫu train %d | dài TB %.1f", kind, n, len(tr),
                tune.sum(), y[tune].mean(), ev.sum(), y[ev].mean(), len(keys), np.mean([len(s) for s in seqs]))
    extra[kind] = {"n": n, "train": len(tr), "tune_bt": float(y[tune].mean()), "eval_bt": float(y[ev].mean()), "eval_n": int(ev.sum()),
                   "mau_hiem_trong_Normal_eval": float(rare_flag[ev & (y == 0)].mean()), "mau_hiem_trong_batthuong_eval": float(rare_flag[ev & (y == 1)].mean())}
    sc = {}
    df = np.zeros(vocab)
    for i in tr:
        df[np.unique(seqs[i])] += 1
    sc["luật hiếm"] = np.array([(-np.log((df[np.unique(s)] + 0.5) / (len(tr) + 1))).max() for s in seqs])
    sc["Markov 2"] = markov_scores(seqs, tr, vocab)
    X = np.log1p(np.array([np.bincount(s, minlength=vocab) for s in seqs], dtype=np.float32))
    mu, sd = X[tr].mean(0), X[tr].std(0) + 1e-6
    sd = np.where(X[tr].std(0) < 1e-6, 1.0, sd)
    Z = (X - mu) / sd
    pca = PCA(0.95, random_state=0).fit(Z[tr])
    sc["PCA"] = ((Z - pca.inverse_transform(pca.transform(Z))) ** 2).sum(1)
    sc["IForest"] = -IsolationForest(n_estimators=100, random_state=0, n_jobs=-1).fit(X[tr]).score_samples(X)
    wl = [windows_of(s, w) for s in seqs]
    owner, wins = np.repeat(np.arange(n), [len(s) for s in seqs]), np.concatenate(wl)
    tr_wins = np.concatenate([wl[i] for i in tr])
    sur, rk = [], []
    for seed in cfg["robustness"]["seeds"]:
        a, r = lstm_scores(wins, owner, n, tr_wins, vocab, cfg, seed, unseen)
        sur.append(a), rk.append(r)
        sc[f"DeepLog xếp hạng seed{seed}"], sc[f"DeepLog trộn seed{seed}"] = r, a
        logger.info("%s seed %d xong", kind, seed)
    sc["DeepLog trộn (TB 5 seed)"] = np.mean(sur, 0)
    sc["DeepLog xếp hạng (TB 5 seed)"] = np.mean(rk, 0)
    for name, s in sc.items():
        rows.append({"kind": kind, "method": name, **metrics(s, y, tune, ev, rare_flag)})
    # bootstrap theo ngày: hiệu AP DeepLog - từng đối chứng
    ei = np.flatnonzero(ev)
    day = end[ei] // 86400
    days = np.unique(day)
    rng = np.random.default_rng(0)
    idx_by = {d: ei[day == d] for d in days}
    ctrl = ["luật hiếm", "Markov 2", "PCA", "IForest"]
    diffs = {c: [] for c in ctrl}
    for _ in range(1000):
        ix = np.concatenate([idx_by[d] for d in rng.choice(days, len(days))])
        if y[ix].sum() in (0, len(ix)):
            continue
        dl = average_precision_score(y[ix], sc["DeepLog trộn (TB 5 seed)"][ix])
        for c in ctrl:
            diffs[c].append(dl - average_precision_score(y[ix], sc[c][ix]))
    extra[kind]["AP_DeepLog_tru_doi_chung"] = {c: [float(np.percentile(v, q)) for q in (2.5, 50, 97.5)] for c, v in diffs.items()}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="configs/config_bgl.yaml")
    cfg = load_config(ap.parse_args().config)
    lines = dict(np.load(cfg["paths"]["bgl_interim"] / "lines.npz"))
    out = ensure_dir(cfg["paths"]["results_dir"])
    rows, extra = [], {}
    for kind in ("global", "node"):
        run_kind(kind, lines, cfg, rows, extra)
        pd.DataFrame(rows).to_csv(out / "bgl_compare.csv", index=False)
        save_json({"meta": run_metadata(cfg), "extra": extra}, out / "bgl_compare.json")
    logger.info("Xong")


if __name__ == "__main__":
    main()
