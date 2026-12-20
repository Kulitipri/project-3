"""
TUẦN 9 — Hỏi người vận hành với độ mịn tự điều chỉnh.

Bước 17 hỏi mỗi mẫu log một lần và tin câu trả lời mãi mãi. Hai điểm yếu chung của mọi bộ log:
  - câu trả lời có thể sai, và không bao giờ được xem lại;
  - một mẫu có thể vừa lành vừa xấu, nên phải chọn tay khoá hỏi riêng cho từng bộ log (BGL theo mẫu, HDFS theo số đếm).
Cơ chế ở đây dùng một quy tắc cho mọi bộ log:
  1. Khoá có nhiều mức từ thô tới mịn. Luôn bắt đầu ở mức thô nhất. Lần đầu hỏi `first` người.
  2. Khi khoá đã có kết luận mà số lần xuất hiện tăng gấp `base`, hỏi thêm một người về trường hợp mới nhất.
  3. Khi các trường hợp cho kết luận trái nhau, hỏi lại ĐÚNG trường hợp cũ tới khi mỗi phía có một trường hợp được ít nhất hai câu trả
     lời đồng ý. Nếu một phía tự đổi thì đó là trả lời nhầm. Nếu cả hai phía đứng vững thì khoá thật sự lẫn hai loại: tách xuống mức mịn
     hơn. Ở mức mịn nhất không tách được nữa thì theo trường hợp mới nhất.
Cảnh báo: khoá mới hoặc đã biết xấu thì báo ngay; chỉ còn khoá đang chờ trả lời thì giữ lại (như `hold` ở bước 17).
"""
import heapq
from dataclasses import dataclass, field

import numpy as np

from src.feedback_novelty import DEADLINE, Data


class People:
    """Câu trả lời sai với xác suất p; hỏi lại cùng một trường hợp thì với xác suất `shared` lặp lại đúng hoặc sai của lần trước."""

    def __init__(self, p=0.0, shared=0.0, seed=0):
        self.p, self.shared, self.rng, self.last = p, shared, np.random.default_rng(seed), {}

    def __call__(self, case, bad: bool) -> bool:
        wrong = self.last.get(case)
        if wrong is None or self.rng.random() >= self.shared:
            wrong = bool(self.rng.random() < self.p)
        self.last[case] = wrong
        return bad != wrong


@dataclass
class Topic:
    """Một khoá hỏi: kết luận hiện tại, các câu trả lời theo từng trường hợp, các chuỗi đang giữ."""
    final: bool  # mức mịn nhất, không tách được nữa
    open: int
    next: int
    seen: int = 1
    bad: bool | None = None
    split: bool = False
    answers: dict = field(default_factory=dict)  # chuỗi -> (lý do, [câu trả lời])
    held: list = field(default_factory=list)


def majority(votes: list) -> bool | None:
    return None if 2 * sum(votes) == len(votes) else 2 * sum(votes) > len(votes)


class AdaptiveQuestions:
    def __init__(self, d: Data, f: np.ndarray, threshold: float, delay: float, people, first=2, base=10, content=None):
        """content: mã nội dung của từng dòng theo chuỗi (mức mịn hơn của mẫu); None thì dùng tập mẫu rồi vector đếm của chuỗi."""
        self.d, self.flag, self.delay, self.people = d, f >= threshold, delay, people
        self.first, self.base, self.content = first, base, content
        always = d.always if d.always is not None else np.zeros(len(d.seqs), bool)
        self.always = always
        self.candidates = np.logical_or.reduceat(self.flag, d.off[:-1]) | always
        n = len(d.seqs)
        self.alert, self.asked, self.late = np.zeros(n, bool), np.zeros(n, int), np.zeros(n)
        self.topics, self.heap, self.count = {}, [], 0
        self.paths: dict = {}  # chuỗi -> [(lý do, các mức khoá)], vì chuỗi đang giữ được xét lại nhiều lần

    def reasons(self, i) -> list[int]:
        e = np.unique(self.d.seqs[i][self.flag[self.d.off[i] : self.d.off[i + 1]]]).tolist()
        return e + [DEADLINE] if self.always[i] else e

    def levels(self, i, reason) -> list[tuple]:
        s = self.d.seqs[i]
        if self.content is not None:
            return [(reason,), (reason, tuple(np.unique(self.content[i][s == reason]).tolist()))]
        kinds, counts = np.unique(s, return_counts=True)
        kinds = tuple(kinds.tolist())
        return [(reason,), ("bộ", kinds), ("đếm", kinds, tuple(counts.tolist()))]

    def truth(self, i, reason) -> bool:
        if self.d.line_labels is not None and reason != DEADLINE:
            return bool(self.d.line_labels[i][self.d.seqs[i] == reason].any())
        return bool(self.d.y[i])

    def ask(self, t, i, reason, key) -> None:
        self.asked[i] += 1
        self.count += 1
        heapq.heappush(self.heap, (t + self.delay, self.count, key, i, reason, self.people((key, i), self.truth(i, reason))))

    def state(self, t, i, arriving: bool) -> tuple[str, tuple | None]:
        """("alert" / "wait" / "ok", khoá đang chờ) của chuỗi i; đặt câu hỏi cho khoá mới và câu hỏi lại khi tới hạn."""
        alert, waiting = False, None
        if i not in self.paths:
            self.paths[i] = [(reason, self.levels(i, reason)) for reason in self.reasons(i)]
        for reason, levels in self.paths[i]:
            key = next((k for k in levels if k not in self.topics or not self.topics[k].split), levels[-1])
            topic = self.topics.get(key)
            if topic is None:
                self.topics[key] = Topic(final=key == levels[-1], open=self.first, next=self.base)
                for _ in range(self.first):
                    self.ask(t, i, reason, key)
                alert = True
                continue
            if arriving:
                topic.seen += 1
                if topic.bad is not None and not topic.open and topic.seen >= topic.next:
                    topic.next, topic.open = topic.seen * self.base, 1
                    self.ask(t, i, reason, key)
            alert |= topic.bad is True
            if topic.bad is None and waiting is None:
                waiting = key
        return ("alert", None) if alert else ("wait", waiting) if waiting else ("ok", None)

    def receive(self, t, key, i, reason, answer) -> None:
        topic = self.topics[key]
        topic.open -= 1
        topic.answers.setdefault(i, (reason, []))[1].append(answer)
        if topic.open:
            return
        view = {j: majority(votes) for j, (_, votes) in topic.answers.items()}
        unsure = [j for j, v in view.items() if v is None]
        if not unsure and len(set(view.values())) == 2:
            for side in (True, False):
                cases = [j for j, v in view.items() if v is side]
                if all(len(topic.answers[j][1]) < 2 for j in cases):
                    unsure.append(cases[-1])
        if unsure:
            for j in unsure:
                topic.open += 1
                self.ask(t, j, topic.answers[j][0], key)
            return
        if len(set(view.values())) == 2 and not topic.final:
            topic.split = True
        else:
            topic.bad = view[max(view, key=lambda j: self.d.end[j])]
        held, topic.held = topic.held, []
        for j in held:
            status, waiting = self.state(t, j, False)
            if status == "alert":
                self.alert[j], self.late[j] = True, t - self.d.end[j]
            elif status == "wait":
                self.topics[waiting].held.append(j)

    def run(self, scope=None) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """Như simulate ở bước 17: (cảnh báo, số lượt hỏi, độ trễ quyết định) theo chuỗi."""
        order = np.flatnonzero(self.candidates & ((self.d.hist | self.d.ev) if scope is None else scope))
        for i in order[np.argsort(self.d.end[order], kind="stable")]:
            while self.heap and self.heap[0][0] <= self.d.end[i]:
                t, _, *rest = heapq.heappop(self.heap)
                self.receive(t, *rest)
            status, waiting = self.state(self.d.end[i], i, True)
            self.alert[i] = status == "alert"
            if status == "wait":
                self.topics[waiting].held.append(i)
        while self.heap:
            t, _, *rest = heapq.heappop(self.heap)
            self.receive(t, *rest)
        return self.alert, self.asked, self.late
