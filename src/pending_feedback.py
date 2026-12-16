"""Gộp theo mẫu số đếm. Tuỳ chọn hỏi thêm khi quy mô nhóm tăng gấp đôi. Chỉ caller biết nhãn thực."""
from dataclasses import dataclass, field


@dataclass
class Group:
    owners: set
    size: int = 1
    blocks: dict = field(default_factory=dict)


class PendingFeedback:
    def __init__(self, timeout, probe=False, hold=True, adaptive=None):
        self.adaptive = adaptive
        self.asked_scores = {}
        self.hold = hold
        self.probe = probe
        if timeout <= 0:
            raise ValueError("Thời gian chờ phải dương")
        self.timeout = timeout
        self.pending = {}
        self.memory = {}

    def submit(self, pattern, block, details, *, at=None, score=None):
        if self.adaptive is not None and not self.adaptive.accepts(at, score):
            return False, False
        send, ask = self._submit(pattern, block, details)
        if ask and self.adaptive is not None:
            self.asked_scores[block] = score
        return send, ask

    def _submit(self, pattern, block, details):
        """Trả về (báo ngay, cần hỏi). Mẫu đã biết xấu vẫn báo ngay khi đang hỏi lại."""
        normal, anomaly = self.memory.get(pattern, (0, 0))
        if normal > anomaly:
            return False, False
        group = self.pending.get(pattern)
        if group is None:
            self.pending[pattern] = Group({block})
            return True, True
        if block in group.blocks:
            return False, False
        group.size += 1
        if self.probe and group.size & (group.size - 1) == 0:
            group.owners.add(block)
            return True, True
        if anomaly or not self.hold:
            return True, False
        group.blocks.setdefault(block, details)
        return False, False

    def close(self, pattern, owner, label=None, *, at=None):
        """Hết hạn thì báo. Phản hồi muộn vẫn là một phiếu nhưng không đóng nhóm mới."""
        if label is not None:
            if self.adaptive is not None:
                self.adaptive.observe(at, pattern, self.asked_scores.pop(owner), label)
            self.memory.setdefault(pattern, [0, 0])[label] += 1
        group = self.pending.get(pattern)
        if group is None or owner not in group.owners:
            return {}
        del self.pending[pattern]
        return group.blocks if label != 0 else {}
