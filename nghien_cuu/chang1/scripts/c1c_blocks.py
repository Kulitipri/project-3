"""Quy tắc chọn đoạn (qualifies) và điều kiện số ngày lệch theo hướng nào: cắt BGL thành các khối liền nhau, mỗi khối train/tune/eval riêng 40/10/50."""
from c1c_common import *
import pandas as pd
from src.hpc_prepare import qualifies
L = lines(); N = len(L["t"]); rows = []
for size in (250_000, 500_000):
    h = dict(block_lines=size, min_alert_lines=100, min_parts_with_alerts=6)
    for b in range(N // size):
        s = slice(b * size, (b + 1) * size); X = {k: v[s] for k, v in L.items()}
        al = X["y"].astype(bool); parts = [int(p.sum()) for p in np.array_split(al, 10)]
        for kind in ("global", "node"):
            try:
                d, c, _ = data(X, kind)
            except Exception as e:
                print(size, b, kind, "lỗi", e); continue
            f = rare(d); ev = d.ev
            if d.y[ev].sum() == 0:
                rows.append(dict(size=size, b=b, kind=kind, ok=qualifies(al, h), n_bad=0)); continue
            q, a, asked, late = run(d, c, f); end = d.end[ev].max()
            f0 = f1_of((seq_max(d, f) >= .5)[ev], d.y[ev])[0]; f1, fp, fn = f1_of(a[ev], d.y[ev]); days = np.ptp(d.end[ev]) / DAY
            seen = a & (d.end + late <= end)
            tl = np.array([x[0] for x in q.log if x[0] >= d.end[ev].min()]); per = np.bincount(((tl - d.end[ev].min()) // DAY).astype(int)) if len(tl) else np.zeros(1)
            rows.append(dict(size=size, b=b, kind=kind, ok=qualifies(al, h), n_bad=int(d.y[ev].sum()), days_total=np.ptp(X["t"]) / DAY, days=days, parts=sum(p > 0 for p in parts),
                             f0=f0, f1=f1, d=f1 - f0, fp=fp, fn=fn, ask=asked[ev].sum(), askd=asked[ev].sum() / days, maxd=per.max(), f1_seen=f1_of(seen[ev], d.y[ev])[0]))
t = pd.DataFrame(rows); pd.set_option("display.width", 250)
print(t.round(3).to_string())
u = t[t.n_bad > 0]
for (size, kind), g in u.groupby(["size", "kind"]):
    for ok, k in g.groupby("ok"):
        print(size, kind, "thoả" if ok else "KHÔNG thoả", len(k), "khối; TB hiệu", round(k.d.mean(), 3), "trung vị", round(k.d.median(), 3), "F1 có hỏi TB", round(k.f1.mean(), 3), "thấp nhất", round(k.f1.min(), 3), "hiệu<=0:", int((k.d <= 0).sum()), "hỏi/ngày trung vị", round(k.askd.median(), 1), "F1 chỉ tính trả lời về trước khi hết log", round(k.f1_seen.mean(), 3))
    print("   khối không có bất thường trong eval (bị loại):", int(((t["size"] == size) & (t.kind == kind) & (t.n_bad == 0)).sum()))
print("theo số ngày của khối (< 5 và >= 5):"); u = u.assign(short=u.days_total < 5)
print(u.groupby(["size", "short"])[["d", "f1", "f1_seen", "askd", "maxd"]].agg(["mean", "median", "count"]).round(3).to_string())
print("tương quan log(số ngày eval) với lượt hỏi/ngày (Spearman):", u[["days", "askd"]].corr("spearman").iloc[0, 1].round(3))
