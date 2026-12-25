"""Đo trên BGL ảnh hưởng của từng lựa chọn/lỗi: chờ mọi khoá, lấy mẫu con train, train lẫn chuỗi lỗi, lúc phiên node thật sự đóng, nhiễu 5%."""
from c1c_common import *


class WaitAll(Logged):
    """Sửa lỗi 1: giữ chuỗi ở MỌI khoá đang chờ, khoá nào về 'xấu' trước thì báo ngay lúc đó."""

    def pending(self, i):
        out = []
        for reason, levels in self.paths[i]:
            key = next((k for k in levels if k not in self.topics or not self.topics[k].split), levels[-1])
            if key in self.topics and self.topics[key].bad is None:
                out.append(key)
        return out

    def receive(self, t, key, i, reason, answer):
        topic = self.topics[key]
        before = topic.held
        # đăng ký thêm: chuỗi đang giữ ở khoá khác nhưng cũng chờ khoá này
        super().receive(t, key, i, reason, answer)
        if (topic.bad is not None or topic.split) and not topic.open:
            for other in list(self.topics.values()):
                if other.bad is None and other.held:
                    keep = []
                    for j in other.held:
                        if any(k == key or key in lv for _, lv in self.paths[j] for k in lv) and self.state(t, j, False)[0] == "alert":
                            self.alert[j], self.late[j] = True, t - self.d.end[j]
                        else:
                            keep.append(j)
                    other.held = keep


L = lines()
for kind in ("global", "node"):
    d, c, ids = data(L, kind)
    f = rare(d); ev = d.ev; days = np.ptp(d.end[ev]) / DAY
    def show(name, q, a, asked, late, dd=d):
        tp = a & ev & (dd.y == 1); lt = late[tp]
        F, fp, fn = f1_of(a[ev], dd.y[ev])
        print(f"{kind} {name}: F1 {F:.4f} FP {fp} FN {fn} hỏi {asked[ev].sum()} ({asked[ev].sum()/days:.2f}/ngày) khoá xấu/lành trong eval; TP muộn {np.mean(lt>0):.4f} trung bình {lt.sum()/3600/len(lt):.2f} giờ; chuỗi muộn {int((lt>0).sum())} tổng giờ muộn {lt.sum()/3600:.0f}")
    show("hiện tại", *run(d, c, f))
    show("chờ mọi khoá (sửa lỗi 1)", *run(d, c, f, cls=WaitAll))
    n1 = int(d.ev.argmax() - d.hist.sum()); nor = np.flatnonzero(d.y[:n1] == 0)
    print("   chuỗi Normal trong 40% đầu", len(nor), "dùng để đếm", len(d.train), "| chuỗi bất thường trong 40% đầu", int(d.y[:n1].sum()))
    show("đếm trên MỌI chuỗi Normal của train", *run(d, c, rare(d, nor)))
    for m in (10000, 5000):
        show(f"đếm trên mẫu con {m}", *run(d, c, rare(d, nor[np.unique(np.linspace(0, len(nor) - 1, m).astype(int))])))
    show("train KHÔNG lọc nhãn (mọi chuỗi 40% đầu)", *run(d, c, rare(d, np.arange(n1))))
    show("không hỏi lại định kỳ (base=1e18)", *run(d, c, f, base=10 ** 18))
    if kind == "node":
        length = np.array([len(s) for s in d.seqs]); gap = length < 100
        print("   phiên đóng do nghỉ > 1 giờ:", gap[ev].mean().round(3), "tổng;", gap[ev & (d.y == 1)].mean().round(3), "trong bất thường")
    for seed_block, shared in ((0, 0), (0, .5)):
        res = []
        for s in range(20):
            q, a, asked, late = run(d, c, f, people=People(.05, shared, 42 + s))
            conf = {i for t in q.topics.values() for i, (r, v) in t.answers.items() if len(v) >= 2 and 2 * sum(v) > len(v) and d.y[i] and not a[i]}
            t0 = d.end[ev].min(); T = np.array([x[0] for x in q.log]);
            res.append((f1_of(a[ev], d.y[ev])[0], asked[ev].sum(), (T >= t0).sum() - asked[ev].sum(), len(conf), sum(t.split for t in q.topics.values()),
                        sum(len(k) == 2 for k in q.topics)))
        r = np.array(res, float); print(f"{kind} nhiễu 5% shared={shared}: F1 trung vị {np.median(r[:,0]):.3f} p5 {np.percentile(r[:,0],5):.3f}; hỏi TB {r[:,1].mean():.0f}; hỏi trong eval bị ghi vào tune TB {r[:,2].mean():.1f}; chuỗi xấu được >=2 phiếu 'xấu' mà không báo TB {r[:,3].mean():.1f}; khoá bị tách TB {r[:,4].mean():.1f}; khoá mịn TB {r[:,5].mean():.1f}")
