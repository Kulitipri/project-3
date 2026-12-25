"""Dùng chung cho các script c1c_*: dựng Data, điểm luật hiếm (không train LSTM) và bản ghi nhật ký câu hỏi. Chạy từ thư mục gốc."""
import os, sys
os.environ.setdefault("OMP_NUM_THREADS", "1")
sys.path.insert(0, os.getcwd())
import numpy as np
from src.adaptive_questions import AdaptiveQuestions, People
from src.bgl_prepare import make_sequences
from src.feedback_novelty import f1_of, line_data, seq_max

RARE = 5
B = dict(window_lines=100, node_gap_sec=3600, node_max_lines=100, train_frac=0.4, tune_frac=0.1, max_train_sequences=20000)
DAY = 86400.0


def lines():
    L = dict(np.load("data/interim/bgl/lines.npz"))
    L["content"] = np.load("data/interim/hpc4/bgl_content.npy")
    return L


def data(L, kind, b=B):
    """(Data, content, chỉ số dòng gốc theo chuỗi)."""
    d = line_data("BGL", L, kind, b)
    content = [r[0] for r in make_sequences(L["t"], L["node"], L["content"], L["y"], kind, b)]
    ids = [r[0] for r in make_sequences(L["t"], L["node"], np.arange(len(L["t"])), L["y"], kind, b)]
    return d, content, ids


def rare(d, train=None):
    """Giống phần `rare` của feedback_novelty.position_models: mẫu có trong <= 5 chuỗi train (mẫu chưa thấy: 0)."""
    df = np.zeros(int(d.flat.max()) + 1, int)
    for i in (d.train if train is None else train):
        df[np.unique(d.seqs[i])] += 1
    return (df[d.flat] <= RARE).astype(float)


class Logged(AdaptiveQuestions):
    """Ghi (thời điểm hỏi, chuỗi, lý do, khoá, loại); loại: mới / hỏi lại định kỳ / làm rõ mâu thuẫn."""

    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self.log, self.concluded = [], []

    def ask(self, t, i, reason, key):
        answers = self.topics[key].answers
        self.log.append((t, i, reason, key, "mới" if not answers else "làm rõ" if i in answers else "hỏi lại"))
        super().ask(t, i, reason, key)


def run(d, content, f, delay=DAY, people=None, first=2, base=10, scope=None, cls=Logged):
    q = cls(d, f, 0.5, delay, people or People(), first, base, content)
    alert, asked, late = q.run(scope)
    return q, alert, asked, late
