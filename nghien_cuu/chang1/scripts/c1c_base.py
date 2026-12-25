"""Kết quả nền trên BGL và phân bố lượt hỏi theo ngày, theo giờ; kế toán lượt hỏi theo THỜI ĐIỂM hỏi so với theo chuỗi."""
from c1c_common import *
from collections import Counter
L = lines()
for kind in ("global", "node"):
    d, c, ids = data(L, kind)
    f = rare(d)
    q, a, asked, late = run(d, c, f)
    ev = d.ev
    s = seq_max(d, f) >= .5
    f0, f1 = f1_of(s[ev], d.y[ev]), f1_of(a[ev], d.y[ev])
    days = np.ptp(d.end[ev]) / DAY
    print("==", kind, "chuỗi eval", ev.sum(), "bất thường", d.y[ev].sum(), "ngày", round(days, 1), "không hỏi", f0, "có hỏi", f1)
    t0 = d.end[ev].min()
    t1 = d.end[ev].max()
    T = np.array([x[0] for x in q.log]); I = np.array([x[1] for x in q.log]); K = np.array([x[4] for x in q.log]); lev = np.array([len(x[3]) for x in q.log])
    print("hỏi cả hist+ev", len(T), "hist", asked[d.hist].sum(), "asked_eval(theo chuỗi)", asked[ev].sum(), "theo thời điểm >= đầu eval", (T >= t0).sum(),
          "| hỏi trong eval về chuỗi hist:", ((T >= t0) & d.hist[I]).sum(), "| sau khi hết log", (T > t1).sum())
    print("loại (theo chuỗi eval):", Counter(K[ev[I]]), "mức mịn:", Counter(lev[ev[I]].tolist()))
    E = T[(T >= t0)]
    day = np.floor((E - t0) / DAY).astype(int)
    per = np.bincount(day, minlength=int(np.ceil(days)) + 1)
    r = lambda p: dict(TB=round(p.mean(), 2), trungvi=np.median(p), p90=np.percentile(p, 90), p95=np.percentile(p, 95), p99=np.percentile(p, 99), max=p.max(), rong=round((p == 0).mean(), 2))
    print("eval/ngày", r(per), "top 5 ngày chiếm", round(np.sort(per)[-5:].sum() / per.sum(), 2), "10% ngày nhiều nhất", round(np.sort(per)[-len(per)//10:].sum() / per.sum(), 2))
    ho = np.bincount(np.floor((E - t0) / 3600).astype(int))
    print("eval/giờ", r(ho), "giờ có hỏi: trung vị", np.median(ho[ho > 0]), "p95", np.percentile(ho[ho > 0], 95))
    h0 = d.end[d.hist].min()
    H = T[T < t0]
    ph = np.bincount(np.floor((H - h0) / DAY).astype(int)); print("tune: ngày", round((t0 - h0) / DAY, 1), "hỏi/ngày", r(ph), ph.tolist())
    al = np.bincount(np.floor((d.end[a & ev] - t0) / DAY).astype(int), minlength=len(per))
    print("chuỗi bị báo/ngày", r(al), "tổng", (a & ev).sum())
    tp = a & ev & (d.y == 1)
    lt = late[tp]; print("TP muộn", (lt > 0).mean().round(3), "trung vị giờ", np.median(lt[lt > 0]) / 3600, "p95", np.percentile(lt[lt>0], 95) / 3600, "max", lt.max() / 3600)
    for lim in (0, 3600, 6 * 3600):
        print("  F1 nếu cảnh báo muộn quá", lim / 3600, "giờ tính là bỏ sót:", f1_of((a & (late <= lim))[ev], d.y[ev]))
