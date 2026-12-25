"""Bổ sung: (a) F1 sự cố với đợt báo giả gộp THEO MẪU gây báo (đối xứng với sự cố); (b) bootstrap theo ngày cho hiệu F1 sự cố;
(c) cắt BGL thành khối: F1 khi bỏ 24 giờ cuối eval so với khi trả lời về sau lúc hết log bị coi là chưa có."""
from c1c_common import *
from c1c_incident_fn import episodes
L = lines()
for kind in ("global", "node"):
    d, c, ids = data(L, kind); f = rare(d); q, a, asked, late = run(d, c, f); none = seq_max(d, f) >= .5
    ev = np.flatnonzero(d.ev); fl = np.concatenate([ids[i] for i in ev]); sq = np.repeat(ev, [len(ids[i]) for i in ev])
    fr = np.concatenate([f[d.off[i]:d.off[i + 1]] for i in ev]) >= .5
    bad = L["y"][fl] == 1
    inc = episodes(L["t"][fl[bad]], L["key"][fl[bad]], 3600)
    for lab, al in (("có hỏi", a), ("không hỏi", none)):
        hit = np.zeros(inc.max() + 1, bool); hit[inc[al[sq[bad]]]] = True
        m = fr & al[sq] & (d.y[sq] == 0)
        fp = len(np.unique(episodes(L["t"][fl[m]], L["key"][fl[m]], 3600)))
        tp, fn = hit.sum(), (~hit).sum()
        print(kind, lab, "sự cố", len(hit), "recall", round(tp / len(hit), 3), "đợt báo giả theo mẫu", fp, "F1 sự cố", round(2 * tp / (2 * tp + fp + fn), 3), "| F1 chuỗi", round(f1_of(al[ev], d.y[ev])[0], 3))
    # lặp lại: mẫu xấu nào là thật sự mới (câu trả lời xấu) trong eval
    t = [k for k, v in q.topics.items() if v.bad]; print("  khoá xấu/lành:", len(t), len(q.topics) - len(t), "; mẫu xấu lần đầu hỏi trong eval:", len({x[3] for x in q.log if x[4] == "mới" and d.ev[x[1]] and q.truth(x[1], x[2])}))
import pandas as pd
rows = []
for size in (250_000, 500_000):
    for b in range(len(L["t"]) // size):
        X = {k: v[b * size:(b + 1) * size] for k, v in L.items()}
        if np.ptp(X["t"]) < 5 * DAY:
            continue
        for kind in ("global", "node"):
            d, c, _ = data(X, kind); f = rare(d); q, a, asked, late = run(d, c, f); ev, end = d.ev, d.end[d.ev].max()
            cut = ev & (d.end <= end - DAY); seen = a & (d.end + late <= end)
            if d.y[ev].sum() == 0: continue
            bad = ev & (d.y == 1)
            rows.append((size, b, kind, np.ptp(d.end[ev]) / DAY, bad.sum(), (bad & ~cut).sum() / bad.sum(), (bad & a & (d.end + late > end)).sum() / bad.sum(),
                         f1_of(a[ev], d.y[ev])[0], f1_of(seen[ev], d.y[ev])[0], f1_of(a[cut], d.y[cut])[0] if d.y[cut].sum() else np.nan))
t = pd.DataFrame(rows, columns="size b kind ngày n_xấu xấu_trong_24h_cuối TP_sau_hết_log F1 F1_coi_chưa_về F1_bỏ_24h_cuối".split())
print(t.round(3).to_string()); print(t.iloc[:, 3:].agg(["mean", "median"]).round(3).to_string())
