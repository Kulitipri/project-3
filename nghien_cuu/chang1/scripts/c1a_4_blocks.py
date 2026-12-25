"""c1a: (i) mô phỏng quy tắc chọn đoạn (hpc_prepare.qualifies + min_days) trên các khúc BGL; (ii) 8 mốc cuốn chiếu với F1 nghiêm ngặt."""
from c1a_common import *
import csv, copy
from src.hpc_prepare import qualifies
from src.feedback_robustness import rolling_split
L = raw_lines(); N = len(L["y"]); rows = []
h = dict(CFG["hpc"])
for size, kinds in ((250_000, ("global",)), (500_000, ("global", "node"))):
    for a in range(0, N - size + 1, size // 2):
        S = {k: v[a:a + size] for k, v in L.items()}
        alert = S["y"].astype(bool); q = qualifies(alert, {**h, "block_lines": size}); days = (S["t"][-1] - S["t"][0]) / DAY
        for kind in kinds:
            d, content = load(kind, S)
            f, _ = rare_score(d)
            none = np.logical_or.reduceat(f > 0, d.off[:-1])
            Q, al, asked, late = mechanism(d, f, content)
            v, v0 = scores(d, al, late), scores(d, none, np.zeros(len(none)))
            de = max(np.ptp(d.end[d.ev]) / DAY, 1 / 24)
            rows.append(dict(size=size, start=a, kind=kind, dat=q, days=round(days, 2), days_eval=round(de, 2), n_bad=int(d.y[d.ev].sum()), F1_none=v0["F1"], F1=v["F1"], F1_0h=v["F1_0h"], F1_khong_xa=v["F1_khong_xa"],
                             FP=v["FP"], FN=v["FN"], muon=v["TP_muon"] / max(v["TP"], 1), hoi=int(asked[d.ev].sum()), hoi_ngay=asked[d.ev].sum() / de, hoi_tune=int(asked[d.hist].sum())))
with open("nghien_cuu/chang1/c1a_doan.csv", "w") as g:
    w = csv.DictWriter(g, rows[0].keys()); w.writeheader(); w.writerows(rows)
import pandas as pd
t = pd.DataFrame(rows); pd.set_option("display.width", 250); pd.set_option("display.max_columns", 30)
t["dai"] = t.days >= 5; t["co_bat_thuong_eval"] = t.n_bad > 0
print(t.round(3).to_string())
print(t.groupby(["size", "kind", "dat", "dai"]).agg(so_doan=("F1", "size"), khong_co_xau=("n_bad", lambda x: int((x == 0).sum())), F1_none=("F1_none", "mean"), F1=("F1", "mean"), F1_0h=("F1_0h", "mean"), F1_khong_xa=("F1_khong_xa", "mean"), muon=("muon", "mean"), FP=("FP", "median"), hoi_ngay=("hoi_ngay", "median"), hoi=("hoi", "median")).round(3).to_string())
print("\n8 mốc cuốn chiếu")
for kind in ("global", "node"):
    d, content = load(kind, L); out = []
    for cut in np.arange(.2, .91, .1):
        rolling_split(d, cut, .1, 20000); f, _ = rare_score(d)
        none = np.logical_or.reduceat(f > 0, d.off[:-1])
        Q, al, asked, late = mechanism(d, f, content); v = scores(d, al, late)
        lab = np.concatenate(d.line_labels); bad = np.bincount(d.flat, lab) > 0
        orc = scores(d, np.logical_or.reduceat(bad[d.flat] & (f > 0), d.off[:-1]), np.zeros(len(d.seqs)))["F1"]
        out.append([cut, d.y[d.ev].sum(), scores(d, none, np.zeros(len(none)))["F1"], v["F1"], v["F1_1h"], v["F1_0h"], v["F1_khong_xa"], orc, v["TP_muon"] / max(v["TP"], 1), asked[d.ev].sum(), asked[d.ev].sum() / (np.ptp(d.end[d.ev]) / DAY)])
    print(kind); print(pd.DataFrame(out, columns="mốc xấu không_hỏi F1 F1_1h F1_0h F1_không_xả tiên_tri_hiếm TP_muộn hỏi hỏi/ngày".split()).round(3).to_string()); print("TB", np.mean(out, 0).round(3))
