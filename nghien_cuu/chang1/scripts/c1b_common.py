"""Dùng chung cho các đối chứng c1b. Chạy từ thư mục gốc dự án: python nghien_cuu/chang1/scripts/c1b_run.py"""
import heapq
import pathlib
import sys
from collections import Counter

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from src.bgl_compare import RARE  # noqa: E402
from src.bgl_prepare import make_sequences  # noqa: E402
from src.config import load_config  # noqa: E402
from src.feedback_novelty import f1_of, line_data  # noqa: E402

DAY = 86400.0
INF = float("inf")
cfg = load_config(str(ROOT / "configs/config_hpc.yaml"))


def load(kind):
    L = dict(np.load(ROOT / "data/interim/bgl/lines.npz"))
    c = np.load(ROOT / "data/interim/hpc4/bgl_content.npy")
    content = [r[0] for r in make_sequences(L["t"], L["node"], c, L["y"], kind, cfg["bgl"])]
    return line_data("BGL", L, kind, cfg["bgl"]), content


def train_df(d):
    df = Counter()
    for i in d.train:
        df.update(np.unique(d.seqs[i]).tolist())
    return df


def rare_flat(d, df=None):
    """Điểm luật hiếm từng vị trí: như phần `rare` của position_models (df tính trên d.train)."""
    df = df or train_df(d)
    m = int(d.flat.max()) + 1
    is_rare = np.array([df.get(e, 0) <= RARE for e in range(m)])
    return is_rare[d.flat].astype(float)


class Events:
    """Các chuỗi có mẫu hiếm trong tune | eval, theo thời gian; mỗi chuỗi: [(mẫu, nhãn thật theo dòng)]."""

    def __init__(self, d, f):
        self.d = d
        cand = np.maximum.reduceat(f, d.off[:-1]) >= 0.5
        cand &= d.hist | d.ev
        o = np.flatnonzero(cand)
        self.order = o[np.argsort(d.end[o], kind="stable")]
        self.rs = {}
        for i in self.order:
            s, lab = d.seqs[i], d.line_labels[i]
            fl = f[d.off[i]:d.off[i + 1]] >= 0.5
            self.rs[i] = [(int(e), bool(lab[s == e].any())) for e in np.unique(s[fl])]
        self.first, self.count = {}, Counter()
        for i in self.order:
            for k, _ in self.rs[i]:
                self.first.setdefault(k, i)
                self.count[k] += 1
        self.patterns = list(self.first)


def simulate(ev: Events, ask, default="always", delay=DAY, hold=True, known=None, cooldown=None, answer=None, truth_extra=None):
    """Bộ mô phỏng chung.
    ask(i, k, lần_thứ, trạng_thái) -> số lượt hỏi (0 = không hỏi). known: {mẫu: xấu?} biết trước. answer(i, k, thật) -> câu trả lời.
    default: 'always' | 'first' cho mẫu không được hỏi; cooldown: giây im sau mỗi lần báo của mẫu (dùng khi không hỏi).
    Trả về (cảnh báo, số lượt hỏi, độ trễ)."""
    d = ev.d
    n = len(d.seqs)
    alert, asked, late = np.zeros(n, bool), np.zeros(n, int), np.zeros(n)
    st = {k: ("bad" if b else "ok") for k, b in (known or {}).items()}  # mẫu -> 'bad' | 'ok' | 'wait' | 'free' (đã gặp, không hỏi)
    seen, last = Counter(), {}
    heap, held, waiting, cnt = [], {}, {}, 0

    def receive(t, k, bad):
        st[k] = "bad" if bad else "ok"
        for j in held.pop(k, []):
            if j not in waiting:
                continue
            if bad:
                alert[j], late[j] = True, t - d.end[j]
                del waiting[j]
            else:
                waiting[j].discard(k)
                if not waiting[j]:
                    del waiting[j]

    for i in ev.order:
        t = d.end[i]
        while heap and heap[0][0] <= t:
            tt, _, k, bad = heapq.heappop(heap)
            receive(tt, k, bad)
        fire, pend = False, []
        for k, truth in ev.rs[i]:
            seen[k] += 1
            s = st.get(k)
            q = ask(i, k, seen[k], s)
            if q:
                asked[i] += q
                cnt += 1
                if delay < INF:
                    heapq.heappush(heap, (t + delay, cnt, k, answer(i, k, truth) if answer else truth))
                if s in (None, "free"):
                    st[k] = "wait"
                    fire = True  # câu hỏi = cảnh báo cho chuỗi được hỏi, như cơ chế hiện tại
                    continue
                s = st[k]
            if s is None:
                st[k] = "free"
                fire, last[k] = True, t
            elif s == "free":
                if cooldown is not None:
                    if t - last[k] >= cooldown:
                        fire = True
                        last[k] = t
                elif default == "always":
                    fire = True
            elif s == "bad":
                fire = True
            elif s == "wait":
                if hold:
                    pend.append(k)
                else:
                    fire = True
        if fire:
            alert[i] = True
        elif pend:
            waiting[i] = set(pend)
            for k in pend:
                held.setdefault(k, []).append(i)
    while heap:
        tt, _, k, bad = heapq.heappop(heap)
        receive(tt, k, bad)
    return alert, asked, late


def incident(d, alert, late=None, gap=3600.0, mask=None):
    """(recall sự cố, precision đợt cảnh báo, F1 sự cố). late: nếu cho thì bỏ cảnh báo muộn."""
    a = alert.copy()
    if late is not None:
        a &= late <= 0
    e = np.flatnonzero(d.ev if mask is None else mask)
    e = e[np.argsort(d.end[e], kind="stable")]
    t, y, a = d.end[e], d.y[e] == 1, a[e]

    def rate(sel, hit):
        ix = np.flatnonzero(sel)
        if not len(ix):
            return 0.0, 0
        g = np.r_[0, np.cumsum(np.diff(t[ix]) > gap)]
        ok = np.zeros(g[-1] + 1, bool)
        np.logical_or.at(ok, g, hit[ix])
        return ok.mean(), len(ok)

    r, nr = rate(y, a)
    p, npv = rate(a, y)
    return r, p, 2 * r * p / max(r + p, 1e-12), nr, npv


def measure(d, res, **info):
    alert, asked, late = res
    f1, fp, fn = f1_of(alert[d.ev], d.y[d.ev])
    tp = alert & d.ev & (d.y == 1)
    days = np.ptp(d.end[d.ev]) / DAY
    r, p, fi, nr, _ = incident(d, alert)
    r0, p0, fi0, _, _ = incident(d, alert, late)
    ei = np.flatnonzero(d.ev)
    h2 = ei[len(ei) // 2:]
    return {**info, "F1": f1, "FP": fp, "FN": fn, "TP": int(tp.sum()), "alerts": int(alert[d.ev].sum()), "asked_eval": int(asked[d.ev].sum()), "asked_total": int(asked.sum()),
            "asked_day": asked[d.ev].sum() / days, "late_frac": float((late[tp] > 0).mean()) if tp.any() else 0.0, "F1_late_miss": f1_of((alert & (late <= 0))[d.ev], d.y[d.ev])[0],
            "F1_half2": f1_of(alert[h2], d.y[h2])[0], "F1_inc": fi, "R_inc": r, "P_inc": p, "F1_inc_ontime": fi0, "n_inc": nr}


never = lambda i, k, m, s: 0
once = lambda i, k, m, s: int(s is None)
