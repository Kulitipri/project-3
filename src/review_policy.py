"""BƯỚC 26: các cách hỏi có giới hạn số lượt, trên log có nhãn dòng. Mỗi câu trả lời chỉ dùng được sau độ trễ.

select: hỏi một người, xin phiếu thứ hai khi mẫu xuất hiện ở chuỗi thứ 5, mọi lượt dùng chung một trần.
reserve: như select nhưng dành ít nhất 60% trần cho lần hỏi đầu của mẫu mới.
once, random, history: các đối chứng (hỏi một lần; ngẫu nhiên cùng số lượt; dùng thêm nhãn dòng lịch sử).
"""
import heapq
from collections import Counter, deque
from dataclasses import dataclass, field

import numpy as np

from src.adaptive_questions import AdaptiveQuestions, majority
from src.bgl_compare import RARE


@dataclass
class Record:
    first: int
    seen: int = 0
    sent: int = 0
    result: bool | None = None
    votes: list = field(default_factory=list)
    waiting: list = field(default_factory=list)


class Stream:
    """Dùng chung đặc trưng bất biến. Chỉ đối chứng hồi cứu truy cập toàn bộ cơ hội hỏi."""

    def __init__(self, d, content, cfg):
        self.d, self.content, self.cfg = d, content, cfg
        self.start = float(d.end[d.ev].min())
        self.delay = cfg["adaptive"]["delay_sec"]
        df = np.zeros(int(d.flat.max()) + 1, int)
        for i in d.train:
            df[np.unique(d.seqs[i])] += 1
        self.rare = df[d.flat] <= RARE
        self.history = {}
        for i in np.flatnonzero(~(d.hist | d.ev)):
            for k, bad in zip(d.seqs[i].tolist(), d.line_labels[i].tolist()):
                self.history[k] = self.history.get(k, False) or bool(bad)

        base = AdaptiveQuestions(d, self.rare, .5, self.delay, None, content=content)
        ix = np.flatnonzero(base.candidates & (d.hist | d.ev))
        self.paths, self.events, self.cuts = {}, [], [0, 0]
        for i in ix[np.argsort(d.end[ix], kind="stable")].tolist():
            keys = base.reasons(i)
            self.paths[i] = [(k, base.levels(i, k)) for k in keys]
            t = float(d.end[i])
            self.events.append((t, i, keys))
            self.cuts[int(t >= self.start)] += len(keys)

    def random_plan(self, counts, seed):
        rng = np.random.default_rng(seed)
        plan, offset, repeats = Counter(), 0, 0
        for size, count in zip(self.cuts, counts, strict=True):
            if count and not size:
                raise ValueError("Không có cơ hội để khớp số lượt trong phần này")
            take = min(size, count)
            plan.update((offset + rng.choice(size, take, replace=False)).tolist())
            if count > take:
                plan.update((offset + rng.choice(size, count - take)).tolist())
                repeats += count - take
            offset += size
        return plan, repeats


class TimedAdaptive(AdaptiveQuestions):
    """Giữ nguyên cơ chế hiện tại. Đếm thêm theo lúc gửi thay vì lúc xảy ra ca."""

    def __init__(self, stream, people):
        a = stream.cfg["adaptive"]
        super().__init__(stream.d, stream.rare, .5, stream.delay, people,
                         a["first"], a["base"], stream.content)
        self.start, self.sent = stream.start, [0, 0]
        self.paths = stream.paths

    def ask(self, t, i, reason, key):
        self.sent[int(t >= self.start)] += 1
        super().ask(t, i, reason, key)


class Review:
    """Một phiếu, xác nhận theo số lần gặp, hoặc lịch ngẫu nhiên cùng chi phí."""

    def __init__(self, stream, people, method, cap=None, plan=None):
        if method not in ("select", "once", "random", "history", "reserve"):
            raise ValueError(method)
        self.s, self.people, self.method = stream, people, method
        self.limit, self.plan = (np.inf if cap is None else cap), plan
        self.r = stream.cfg["review"]
        self.total, self.sent = 0, [0, 0]
        self.records, self.queue = {}, []
        self.reserve = method == "reserve"
        self.confirmations = 0
        self.backlog = deque()
        if self.reserve:
            if cap is None or cap < 0 or not 0 <= self.r["confirm_initial_pct"] <= self.r["confirm_max_pct"] <= 100:
                raise ValueError("Phải có trần và tỷ lệ xác nhận hợp lệ")
            self.origin = stream.events[0][0] if stream.events else None
        self.alert = np.zeros(len(stream.d.y), bool)
        self.late = np.zeros(len(stream.d.y), float)

    def can_confirm(self, t, count=1):
        if self.total + count > self.limit:
            return False
        if not self.reserve:
            return True
        lo, hi = self.r["confirm_initial_pct"], self.r["confirm_max_pct"]
        fraction = min(1., (t - self.origin) / self.s.delay) if self.s.delay else 1.
        allowed = int(self.limit * (lo + (hi - lo) * fraction) / 100)
        return self.confirmations + count <= allowed

    def drain(self, t):
        while self.backlog and self.can_confirm(t):
            k = self.backlog.popleft()
            rec = self.records[k]
            self.send(t, rec.first, k, rec)

    def send(self, t, i, k, rec):
        d = self.s.d
        assert self.total < self.limit
        if rec.sent and self.method != "random":
            self.confirmations += 1
        self.total += 1
        self.sent[int(t >= self.s.start)] += 1
        rec.sent += 1
        truth = bool(d.line_labels[i][d.seqs[i] == k].any())
        answer = self.people(((k,), i), truth)
        heapq.heappush(self.queue, (t + self.s.delay, self.total, k, answer))

    def check_extra(self, t, k, rec):
        if (rec.seen >= self.r["extra_at"] and rec.sent == len(rec.votes) == 3
                and rec.votes[0] != rec.votes[1] and self.can_confirm(t, 2)):
            for _ in range(2):
                self.send(t, rec.first, k, rec)

    def receive(self, t, serial, k, answer):
        if self.backlog:
            self.drain(t)
        rec = self.records[k]
        rec.votes.append(answer)
        if self.method == "random":
            rec.result = answer
        else:
            if len(rec.votes) < rec.sent:
                return
            decision = majority(rec.votes)
            if decision is None and self.can_confirm(t):
                self.send(t, rec.first, k, rec)
                return
            rec.result = True if decision is None else decision
            if self.method in ("select", "reserve"):
                self.check_extra(t, k, rec)
        # Mỗi chuỗi chờ mọi lý do chưa ngã ngũ. Chỉ báo lần đầu được xác nhận xấu.
        if rec.result:
            for i in rec.waiting:
                if not self.alert[i]:
                    self.alert[i], self.late[i] = True, t - self.s.d.end[i]
        rec.waiting.clear()

    def run(self):
        event = 0
        random = self.method == "random"
        for t, i, keys in self.s.events:
            while self.queue and self.queue[0][0] <= t:
                self.receive(*heapq.heappop(self.queue))
            if self.backlog:
                self.drain(t)
            pending, fire = [], False
            for k in keys:
                rec = self.records.get(k)
                if rec is None:
                    rec = self.records[k] = Record(i)
                    if self.method == "history" and k in self.s.history:
                        rec.result = self.s.history[k]
                rec.seen += 1
                if random:
                    times = self.plan.get(event, 0)
                    event += 1
                    if times and not rec.sent:
                        fire = True
                    for _ in range(times):
                        self.send(t, i, k, rec)
                elif rec.seen == 1 and rec.result is None and self.total < self.limit:
                    self.send(t, i, k, rec)
                    fire = True
                elif self.method in ("select", "reserve"):
                    if rec.seen == self.r["verify_at"] and rec.sent == 1:
                        if self.can_confirm(t):
                            self.send(t, rec.first, k, rec)
                        elif self.reserve:
                            self.backlog.append(k)
                    if rec.seen == self.r["extra_at"]:
                        self.check_extra(t, k, rec)

                if rec.result is not None:
                    fire |= rec.result
                elif rec.sent:
                    pending.append(rec)
                elif not random or rec.seen == 1:
                    fire = True
            if fire:
                self.alert[i] = True
            else:
                for rec in pending:
                    rec.waiting.append(i)
        while self.queue:
            self.receive(*heapq.heappop(self.queue))
        assert not any(r.waiting for r in self.records.values())
        return self.alert, self.late, self.sent
