"""c1a (c): F1 của cơ chế hiện tại (luật hiếm + tự điều chỉnh, trễ 24 giờ, BGL 40/10/50) khi người trả lời không hoàn hảo.
Tham số chốt trước khi chạy: 40 lần mô phỏng mỗi dòng; báo trung vị, phân vị 5, F1 không nhận báo muộn, số lượt hỏi gán cho eval, số chuỗi xấu bỏ sót."""
from c1a_common import *
import time, csv, re
# Chạy tiếp được: mỗi dòng ghi ngay vào c1a_tra_loi.log, cấu hình đã có thì bỏ qua. CSV dựng lại từ file log này (số làm tròn 3 chữ số).
LOG = "nghien_cuu/chang1/c1a_tra_loi.log"
done = {m.groups() for m in re.finditer(r"^kind=(\S+) case=(.*?) draws=", open(LOG).read() if os.path.exists(LOG) else "", re.M)}
DRAWS = 40
L, rows = raw_lines(), []
def shrink(d, f, content, extra):
    ix = np.flatnonzero((d.hist | d.ev) & (np.logical_or.reduceat(f > 0, d.off[:-1]) | (d.y == 1)))
    s = Data(d.name, [d.seqs[i] for i in ix], d.y[ix], d.end[ix], np.array([], int), d.hist[ix], d.ev[ix], line_labels=[d.line_labels[i] for i in ix])
    return s, np.concatenate([f[d.off[i]:d.off[i+1]] for i in ix]), [content[i] for i in ix]
for kind in ("global", "node"):
    d0, c0 = load(kind, L); f0, _ = rare_score(d0)
    d, f, content = shrink(d0, f0, c0, None)
    labels = d.line_labels
    def go(name, draws, people, answer="dòng", **kw):
        if (kind, name) in done:
            return
        d.line_labels = labels if answer == "dòng" else None
        r = []
        t = time.time()
        for s in range(draws):
            q, a, asked, late = mechanism(d, f, content, people=people(s), seed=s, **kw)
            v = scores(d, a, late)
            open_ = sum(len(x.held) for x in q.topics.values())
            r.append((v["F1"], v["F1_0h"], v["FP"], v["FN"], asked[d.ev].sum(), open_, sum(x.split for x in q.topics.values())))
        r = np.array(r, float); m = np.median(r, 0)
        row = dict(kind=kind, case=name, draws=draws, F1=m[0], F1_p5=np.percentile(r[:, 0], 5), F1_min=r[:, 0].min(), F1_khong_bao_muon=m[1], FP=m[2], FN=m[3], hoi_eval=m[4], con_giu=m[5], tach=m[6])
        rows.append(row)
        with open(LOG, "a") as g:
            print(" ".join(f"{k}={v:.3f}" if isinstance(v, float) else f"{k}={v}" for k, v in row.items()), f"({time.time()-t:.0f}s)", file=g)
    go("đúng, nhãn dòng", 1, lambda s: People())
    go("đúng, chỉ thấy nhãn cả chuỗi", 1, lambda s: People(), "chuỗi")
    for p in (.05, .1, .2):
        go(f"sai {p:.0%} độc lập", DRAWS, lambda s: People(p, 0, s))
        go(f"sai {p:.0%}, một nửa lặp lại cùng ca", DRAWS, lambda s: People(p, .5, s))
        go(f"sai {p:.0%} cố định theo mẫu, mỗi người một kiểu (3 người)", DRAWS, lambda s: SystematicPeople(p, 3, s))
        go(f"sai {p:.0%} cố định theo mẫu, cả nhóm cùng sai", DRAWS, lambda s: SystematicPeople(p, 1, s))
    for q in (.1, .2, .4):
        for pol in ("mat", "hoi_lai", "xau", "lanh"):
            go(f"không trả lời {q:.0%} từng lượt, xử lý={pol}", DRAWS, lambda s: People(), noans=q, policy=pol)
        for pol in ("mat", "xau", "lanh"):
            go(f"không biết {q:.0%} số mẫu (mọi người), xử lý={pol}", DRAWS, lambda s: People(), noans=q, policy=pol, by_template=True)
    go("chỉ nhãn chuỗi + sai 5% độc lập", DRAWS, lambda s: People(.05, 0, s), "chuỗi")
keys = ["kind", "case", "draws", "F1", "F1_p5", "F1_min", "F1_khong_bao_muon", "FP", "FN", "hoi_eval", "con_giu", "tach"]
pat = re.compile("^" + " ".join(f"{k}=(.*?)" for k in keys) + r" \(\d+s\)$", re.M)
with open("nghien_cuu/chang1/c1a_tra_loi.csv", "w") as g:
    w = csv.writer(g); w.writerow(keys); w.writerows(m.groups() for m in pat.finditer(open(LOG).read()))
