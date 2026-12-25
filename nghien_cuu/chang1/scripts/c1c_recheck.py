"""Hỏi lại định kỳ (base = 10) có đáng tiền không khi trả lời sai 5%: 40 lần mô phỏng trên BGL, so với không hỏi lại định kỳ."""
from c1c_common import *
L = lines()
for kind in ("global", "node"):
    d, c, _ = data(L, kind); f = rare(d); ev = d.ev
    for shared in (0, .5):
        for base in (10, 10 ** 18):
            r = []
            for s in range(40):
                q = AdaptiveQuestions(d, f, .5, DAY, People(.05, shared, 42 + s), 2, base, c); a, asked, _ = q.run()
                r.append((f1_of(a[ev], d.y[ev])[0], asked[ev].sum()))
            r = np.array(r); print(kind, "shared", shared, "base", base if base < 100 else "không hỏi lại", "F1 TB %.3f trung vị %.3f p5 %.3f thấp nhất %.3f; hỏi %.0f" % (r[:, 0].mean(), np.median(r[:, 0]), np.percentile(r[:, 0], 5), r[:, 0].min(), r[:, 1].mean()))
