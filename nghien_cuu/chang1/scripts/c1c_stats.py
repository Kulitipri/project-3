"""Tính lại thống kê bước 25 từ bảng 16 dòng trong README (dòng 830-845, làm tròn 3 chữ số)."""
import re, numpy as np, pandas as pd
from scipy import stats
rows = []
for line in open("README.md"):
    m = re.match(r"\| (Liberty|Spirit|Thunderbird) (\d+), (toàn hệ thống|theo máy) \|(.*)\|", line)
    if m:
        v = [float(x.replace(",", ".")) for x in m[4].split("|")]
        rows.append([m[1], f"{m[1]} {m[2]}", m[3], *v])
t = pd.DataFrame(rows, columns=["sys", "block", "kind", "f0", "f1", "dl", "both", "ask"])
assert len(t) == 16
t["d"] = t.f1 - t.f0
print(t[["block", "kind", "d", "ask"]].to_string())
print("TB hiệu", t.d.mean(), "trung vị", t.d.median(), "SD", t.d.std(), "TB f0", t.f0.mean(), "f1", t.f1.mean(), "trung vị f0,f1", t.f0.median(), t.f1.median())
rng = np.random.default_rng(0); N = 20000
ci = lambda b: np.round(np.percentile(b, [2.5, 97.5]), 3)
x = t.d.to_numpy()
print("KTC theo ô", ci(x[rng.integers(0, 16, (N, 16))].mean(1)))
bl = t.groupby("block", sort=False).agg(sys=("sys", "first"), d=("d", "mean"), ask=("ask", "mean"))
b = bl.d.to_numpy(); print("theo đoạn:", bl.round(3).to_dict("index")); print("KTC theo đoạn", ci(b[rng.integers(0, 8, (N, 8))].mean(1)))
G = {s: g.d.to_numpy() for s, g in bl.groupby("sys")}; S = list(G)
sm = np.array([G[s].mean() for s in S]); print("TB từng hệ thống", dict(zip(S, sm.round(3))), "TB của TB", sm.mean().round(3), "trung vị hệ thống", np.median(sm).round(3))
pick = rng.integers(0, 3, (N, 3))
print("KTC theo hệ thống (gộp ô, trọng số theo số đoạn)", ci([np.concatenate([G[S[i]] for i in p]).mean() for p in pick]), "(TB của TB)", ci(sm[pick].mean(1)), "min..max TB hệ thống", sm.min().round(3), sm.max().round(3))
two = [np.mean([G[S[i]][rng.integers(0, len(G[S[i]]), len(G[S[i]]))].mean() for i in p]) for p in pick]
two_w = [np.concatenate([G[S[i]][rng.integers(0, len(G[S[i]]), len(G[S[i]]))] for i in p]).mean() for p in pick]
print("KTC hai tầng: TB của TB", ci(two), "trọng số đoạn", ci(two_w))
for n, v in (("ô (sai: coi 16 độc lập)", x), ("đoạn", b), ("hệ thống", sm)):
    r = stats.ttest_1samp(v, 0); k = r.confidence_interval()
    print(f"t-test {n}: n={len(v)} TB {v.mean():.3f} KTC [{k.low:.3f}; {k.high:.3f}] p={r.pvalue:.4f}; dấu một phía p={0.5**len(v):.2g}, hai phía {min(1,2*0.5**len(v)):.2g}; Wilcoxon hai phía p={stats.wilcoxon(v).pvalue:.3g}")
for thr in (0.005, 0.01, 0.02, 0.05, 0.1): print("ô tăng >", thr, int((x > thr).sum()), "/16; đoạn", int((b > thr).sum()), "/8")
for s in S:
    r = bl[bl.sys != s].d; print("bỏ", s, "TB theo đoạn", r.mean().round(3), "TB của TB", np.mean([G[k].mean() for k in S if k != s]).round(3))
print("Đóng góp vào +0,285:", {s: (t[t.sys == s].d.sum() / 16).round(3) for s in S}, {s: (t[t.sys == s].d.sum() / x.sum()).round(3) for s in S})
print("bỏ từng đoạn:", {k: bl.drop(k).d.mean().round(3) for k in bl.index})


def icc(groups):
    k = len(groups); n = np.array([len(g) for g in groups]); N_ = n.sum(); a = np.concatenate(groups); m = a.mean()
    msb = sum(len(g) * (g.mean() - m) ** 2 for g in groups) / (k - 1); msw = sum(((g - g.mean()) ** 2).sum() for g in groups) / (N_ - k)
    n0 = (N_ - (n ** 2).sum() / N_) / (k - 1); r = (msb - msw) / (msb + (n0 - 1) * msw)
    return r, stats.f.sf(msb / msw, k - 1, N_ - k), n0
for nm, gr in (("đoạn (2 cách gom)", [g.d.to_numpy() for _, g in t.groupby("block")]), ("hệ thống, đơn vị ô", [g.d.to_numpy() for _, g in t.groupby("sys")]), ("hệ thống, đơn vị đoạn", list(G.values()))):
    r, p, n0 = icc(gr); print("ICC", nm, round(r, 3), "p(F)", round(p, 4), "n0", round(n0, 2), "số mẫu hiệu dụng ~", round(16 / (1 + (n0 - 1) * max(r, 0)) if "đoạn (" in nm or "ô" in nm else 8 / (1 + (n0 - 1) * max(r, 0)), 1))
pv = t.pivot(index="block", columns="kind", values="d"); print("tương quan hai cách gom của cùng đoạn: Pearson", pv.corr().iloc[0, 1].round(3), "Spearman", pv.corr("spearman").iloc[0, 1].round(3))
print("tương quan f0 và hiệu", np.corrcoef(t.f0, t.d)[0, 1].round(3), "| hiệu nếu tính tỉ lệ lỗi đã xoá (f1-f0)/(1-f0):", ((t.f1 - t.f0) / (1 - t.f0).clip(lower=1e-9)).round(2).tolist())
for k, g in t.groupby("kind"): print(k, "TB", g.d.mean().round(3), "trung vị", g.d.median())
sy = t.groupby("sys").ask
print("lượt hỏi/ngày: trung vị ô", t.ask.median(), "TB ô", t.ask.mean().round(1), "trung vị theo đoạn", bl.ask.median(), "theo hệ thống (TB)", sy.mean().round(1).to_dict(), "(trung vị)", sy.median().to_dict())
print("LOO trung vị lượt hỏi", {s: t[t.sys != s].ask.median() for s in S})
