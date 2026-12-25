"""c1a: (i) Drain3 không nhìn tương lai: parse riêng phần đầu của BGL.log phải cho đúng mã mẫu của bản parse cả log; (ii) tóm tắt c1a_doan.csv."""
from c1a_common import *
import re, itertools, tempfile, pandas as pd
from src.bgl_prepare import parse_lines
from src.parse_logs import create_template_miner
L = raw_lines()
for n in (200_000, 800_000):
    t, node, k, y, _ = parse_lines("data/raw/BGL/BGL.log", create_template_miner(CFG["paths"]["drain_config"]), n)
    print(f"Drain3, chỉ parse {n} dòng đầu: mã mẫu trùng {np.mean(k == L['key'][:n]):.6f}, nhãn trùng {np.mean(y == L['y'][:n]):.6f}")
t = pd.read_csv("nghien_cuu/chang1/c1a_doan.csv")
for nm, g in (("250k", t[t["size"] == 250000]), ("500k", t[t["size"] == 500000]), ("500k đạt quy tắc và >=5 ngày", t[(t["size"] == 500000) & t.dat & (t.days >= 5)])):
    g = g[g.n_bad > 0]
    print(f"{nm}: {len(g)} ô có bất thường trong eval; TB không hỏi {g.F1_none.mean():.3f}, có hỏi {g.F1.mean():.3f}, nghiêm ngặt {g.F1_0h.mean():.3f}; F1 > không hỏi ở {(g.F1>g.F1_none).sum()}, nghiêm ngặt > không hỏi ở {(g.F1_0h>g.F1_none).sum()}, nghiêm ngặt thấp hơn {(g.F1_0h<g.F1_none).sum()}")
x = t[["days_eval", "hoi_ngay", "hoi"]].corr("spearman"); print(x.round(2).to_string())
for l in (.05, .1, .2, .3, .447, .48): print(f"F1 công bố 0,957 với tỉ lệ bắt muộn {l:.0%} -> F1 không nhận báo muộn {2*(1-l)/(2/.957-l):.3f}")
print("Thunderbird theo máy (README: 0,828, 48%) ->", round(2*.52/(2/.828-.48), 3))
