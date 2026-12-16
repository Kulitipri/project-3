"""Ngưỡng lọc tại thời điểm quyết định sau bước chờ xác nhận. LSTM và hai luật giữ nguyên."""
from collections import defaultdict, deque
from statistics import median


class AdaptiveThreshold:
    """Chỉ dùng câu trả lời đã về trong [mốc - history, mốc), kể cả khi log thưa.

    Mỗi mẫu thuần Normal góp một trung vị. Mẫu lẫn nhãn được coi là có rủi ro.
    Lấy ngưỡng lớn nhất trong lưới không vượt trung vị các mẫu Normal và thấp
    hơn mọi điểm đã xác nhận bất thường. Thiếu mẫu thì quay về ngưỡng cố định.
    Không ước lượng FP/giờ từ các câu trả lời vì chỉ block đã báo mới có nhãn.
    """

    def __init__(self, cfg, base, lock):
        settings = cfg["week8"]["adaptive"]
        self.period = settings["period_sec"]
        self.history = settings["history_sec"]
        self.minimum = settings["min_patterns_per_class"]
        if min(self.period, self.history, self.minimum) <= 0:
            raise ValueError("Chu kỳ, độ dài lịch sử và số mẫu tối thiểu phải dương")
        self.base = self.current = base
        self.grid = [g for g in cfg["streaming"]["surprisal_grid"] if g > base]
        self.next_update = (int(lock // self.period) + 1) * self.period
        self.recent = deque()
        self.log = []
        self.filtered = 0

    def advance(self, now):
        while self.next_update <= now:
            tick = self.next_update
            self.next_update += self.period
            while self.recent and self.recent[0][0] < tick - self.history:
                self.recent.popleft()
            normal, bad = defaultdict(list), {}
            for _, key, score, label in self.recent:
                if label:
                    bad[key] = min(score, bad.get(key, score))
                else:
                    normal[key].append(score)
            clean = [median(v) for key, v in normal.items() if key not in bad]
            self.current = self.base
            if min(len(clean), len(bad)) >= self.minimum:
                target, guard = median(clean), min(bad.values())
                self.current = max((g for g in self.grid if g <= target and g < guard), default=self.base)
            self.log.append(dict(at=tick, normal=len(clean), abnormal=len(bad), threshold=self.current))

    def observe(self, at, pattern, score, label):
        self.advance(at)
        self.recent.append((at, pattern, score, label))

    def accepts(self, at, score):
        self.advance(at)
        if score > self.current:
            return True
        self.filtered += 1
        return False
