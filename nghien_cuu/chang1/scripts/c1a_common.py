"""c1a — phần dùng chung: nạp BGL, dựng điểm luật hiếm như position_models (feedback_novelty.py:151-164) mà không train LSTM,
các kiểu người trả lời, và các cách tính F1. Chạy mọi script c1a_* từ thư mục gốc dự án (PYTHONPATH=. python nghien_cuu/chang1/scripts/...)."""
import sys, os
sys.path.insert(0, os.getcwd())
import numpy as np
from src.adaptive_questions import AdaptiveQuestions, People
from src.bgl_prepare import make_sequences
from src.config import load_config
from src.feedback_novelty import Data, f1_of, line_data

RARE, DAY = 5, 86400.0
CFG = load_config("configs/config_hpc.yaml")


def raw_lines():
    L = dict(np.load("data/interim/bgl/lines.npz"))
    L["content"] = np.load("data/interim/hpc4/bgl_content.npy")
    return L


def load(kind, L=None, b=None):
    L, b = L or raw_lines(), b or CFG["bgl"]
    content = [r[0] for r in make_sequences(L["t"], L["node"], L["content"], L["y"], kind, b)]
    return line_data("BGL", L, kind, b), content


def rare_score(d, train=None, limit=RARE):
    """df[mẫu] = số chuỗi train chứa mẫu; hiếm khi df <= 5 (mẫu chưa thấy có df = 0)."""
    df = np.zeros(int(d.flat.max()) + 1)
    for i in (d.train if train is None else train):
        df[np.unique(d.seqs[i])] += 1
    return (df[d.flat] <= limit).astype(float), df


class Logged(AdaptiveQuestions):
    """Cơ chế gốc, thêm sổ ghi mọi lượt hỏi (thời điểm, khoá, chuỗi, mẫu) và cách xử lý khi không có câu trả lời.
    noans: xác suất một lượt hỏi không có câu trả lời. policy: 'mat' = câu trả lời không bao giờ về (mã hiện tại không xử lý: topic.open không
    về 0); 'hoi_lai' = sau `delay` thì hỏi lại; 'xau' / 'lanh' = bỏ phiếu trống, nếu mọi phiếu trống thì coi là xấu / lành.
    by_template: 'không biết' cố định theo mẫu thay vì độc lập từng lượt."""

    def __init__(self, *a, noans=0.0, policy=None, by_template=False, seed=0, **kw):
        super().__init__(*a, **kw)
        self.noans, self.policy, self.by_template, self.book = noans, policy, by_template, []
        self.r2, self.unk = np.random.default_rng(10_000 + seed), {}

    def ask(self, t, i, reason, key):
        self.book.append((t, key, i, reason))
        super().ask(t, i, reason, key)
        if self.noans:
            if self.by_template:
                none = self.unk.setdefault(reason, self.r2.random() < self.noans)
            else:
                none = self.r2.random() < self.noans
            if none:  # rút câu vừa đẩy vào hàng đợi (count là duy nhất)
                j = next(j for j, h in enumerate(self.heap) if h[1] == self.count)
                h = self.heap[j]
                self.heap[j] = self.heap[-1]
                self.heap.pop()
                import heapq
                heapq.heapify(self.heap)
                if self.policy != "mat":
                    heapq.heappush(self.heap, (*h[:5], None))

    def receive(self, t, key, i, reason, answer):
        if answer is not None:
            return super().receive(t, key, i, reason, answer)
        topic = self.topics[key]
        if self.policy == "hoi_lai":
            return self.ask(t, i, reason, key)  # open không đổi
        topic.open -= 1
        if topic.open:
            return
        if topic.answers:  # còn phiếu thật: xét lại như mã gốc
            j, (r, votes) = next(reversed(topic.answers.items()))
            topic.open += 1
            return super().receive(t, key, j, r, votes.pop())
        topic.bad = self.policy == "xau"
        held, topic.held = topic.held, []
        for j in held:
            status, waiting = self.state(t, j, False)
            if status == "alert":
                self.alert[j], self.late[j] = True, t - self.d.end[j]
            elif status == "wait":
                self.topics[waiting].held.append(j)


class SystematicPeople(People):
    """Người sai thì sai mãi ở mẫu đó. n_people=1: cả nhóm cùng hiểu sai một mẫu; n_people=3: mỗi người có bộ mẫu hiểu sai riêng,
    các lượt hỏi của một mẫu xoay vòng qua 3 người."""

    def __init__(self, p, n_people, seed):
        super().__init__(p, 0, seed)
        self.n, self.fixed, self.turn = n_people, {}, {}

    def __call__(self, case, bad):
        i = case[1]
        m = case[0][0]  # mẫu
        who = self.turn[m] = (self.turn.get(m, -1) + 1) % self.n
        if (m, who) not in self.fixed:
            self.fixed[m, who] = bool(self.rng.random() < self.p)
        return bad != self.fixed[m, who]


def scores(d, alert, late, mask=None):
    """F1 công bố; F1 chỉ nhận báo muộn < 1 giờ; F1 không nhận báo muộn (chuỗi bất thường báo muộn -> bỏ sót; báo nhầm muộn vẫn là báo nhầm);
    F1 nếu không xả hàng đợi sau dòng log cuối."""
    m = d.ev if mask is None else mask
    y, out = d.y, {}
    out["F1"], out["FP"], out["FN"] = f1_of(alert[m], y[m])
    for name, bad in (("F1_1h", late >= 3600), ("F1_0h", late > 0), ("F1_khong_xa", (late > 0) & (d.end + late > d.end[m].max()))):
        keep = alert & ~(bad & (y == 1))
        out[name] = f1_of(keep[m], y[m])[0]
    tp = alert & m & (y == 1)
    out["TP"], out["TP_muon"] = int(tp.sum()), int((late[tp] > 0).sum())
    lt = late[tp & (late > 0)] / 3600
    out["tre_trung_vi_h"] = float(np.median(lt)) if len(lt) else 0.0
    return out


def mechanism(d, f, content, people=None, delay=DAY, first=2, base=10, **kw):
    q = Logged(d, f, 0.5, delay, people or People(), first, base, content, **kw)
    alert, asked, late = q.run()
    return q, alert, asked, late
