"""Phân rã 2×2 (trả lời × gộp) và so A4 với từng seed của R1; KTC 95% lấy mẫu lại theo ngày, 1.000 lần."""
import json

from c1b_common import *

out = {}
for kind in ("global", "node"):
    d, _ = load(kind)
    ev = Events(d, rare_flat(d))
    r = {"A0": simulate(ev, never)[0], "E1": simulate(ev, never, "first")[0], "A2": simulate(ev, once, hold=False)[0], "A3": simulate(ev, once)[0]}
    # đợi trả lời: A3 mà mẫu "xấu" không bao giờ có được chuỗi gộp trả lại (chỉ tính phần báo đúng giờ)
    e = np.flatnonzero(d.ev)
    day = (d.end[e] // DAY).astype(int)
    u, ix = np.unique(day, return_inverse=True)
    y = d.y[e] == 1
    C = {k: np.stack([np.bincount(ix, z, len(u)) for z in ((a[e] & y), (a[e] & ~y), (~a[e] & y))], 1) for k, a in r.items()}

    def parts(w):
        F = {k: (lambda c: 2 * c[0] / max(2 * c[0] + c[1] + c[2], 1))(w @ c) for k, c in C.items()}
        ans, mer = ((F["A2"] - F["A0"]) + (F["A3"] - F["E1"])) / 2, ((F["E1"] - F["A0"]) + (F["A3"] - F["A2"])) / 2
        return dict(tong=F["A3"] - F["A0"], tra_loi=ans, gop=mer, tuong_tac=F["A3"] - F["A2"] - F["E1"] + F["A0"], tra_loi_khong_gop=F["A2"] - F["A0"], gop_khong_tra_loi=F["E1"] - F["A0"], gop_khi_co_tra_loi=F["A3"] - F["A2"], tra_loi_khi_gop=F["A3"] - F["E1"])

    p = parts(np.ones(len(u)))
    rng = np.random.default_rng(0)
    B = [parts(np.bincount(rng.integers(0, len(u), len(u)), minlength=len(u)).astype(float)) for _ in range(1000)]
    out[kind] = {k: [round(v, 3), *[round(float(np.percentile([b[k] for b in B], q)), 3) for q in (2.5, 97.5)]] for k, v in p.items()}
json.dump(out, open(pathlib.Path(__file__).parent / "c1b_phan_ra.json", "w"), ensure_ascii=False, indent=1)
print(json.dumps(out, ensure_ascii=False, indent=1))
