"""
BƯỚC 25 (tuần 9) — Ghép luật hiếm với mô hình chuỗi trong cơ chế hỏi tự điều chỉnh.

Lớp lỗi thấy ở bước 24 (Liberty theo máy): mô hình chuỗi cho điểm cao ở một dòng LÀNH đứng cạnh dòng lỗi. Người vận hành trả lời "lành" cho
dòng đó và cả chuỗi được bỏ qua, dù trong chuỗi còn một mẫu chưa ai xem. Sửa ở tầng lý do cảnh báo, không theo mẫu cụ thể:
  - mẫu hiếm (có trong tối đa 5 chuỗi train) LUÔN là lý do phải hỏi;
  - mô hình chuỗi chỉ thêm lý do ở những dòng mang mẫu đã quen;
  - (eps, ngưỡng) của mô hình chọn trên tune khi đã ghép, trong đó có lựa chọn TẮT mô hình. Chỉ bật khi số lỗi trên tune
    giảm có ý nghĩa (kiểm định dấu 5%); hoà điểm thì chọn cấu hình ít câu hỏi hơn.
Markov bậc 2 ghép theo đúng cách đó là đối chứng: phần tăng chỉ thuộc về học sâu nếu DeepLog hơn cả Markov.
"""
import numpy as np

from src.adaptive_questions import AdaptiveQuestions, People
from src.feedback_novelty import Data, PositionModels, f1_of, thresholds
from src.feedback_robustness import distinct, part

RARE_SCORE, OFF = 1e9, 1e8  # mẫu hiếm luôn vượt ngưỡng, kể cả khi mô hình tắt


def combined(rare: np.ndarray, score: np.ndarray) -> np.ndarray:
    return np.where(rare > 0, RARE_SCORE, score)


def part_with_content(d: Data, f: np.ndarray, keep: np.ndarray, content):
    sub, g = part(d, f, keep)
    sub.always = None if d.always is None else d.always[keep]
    return sub, g, None if content is None else [content[i] for i in np.flatnonzero(keep)]


def better(new: np.ndarray, old: np.ndarray) -> bool:
    """Kiểm định dấu một phía 5% trên các chuỗi mà đúng một trong hai bộ sai (new, old: mặt nạ chuỗi sai)."""
    fixed, broken = int((old & ~new).sum()), int((new & ~old).sum())
    return fixed - broken > 1.645 * np.sqrt(fixed + broken)


def choose(d: Data, pm: PositionModels, name: str, eps_grid: list, delay: float, content, first: int, base: int) -> dict:
    """(eps, ngưỡng) tốt nhất trên tune, chỉ mô phỏng trên tune. Mô hình chỉ được bật khi giảm lỗi có ý nghĩa so với tắt."""

    def score(g, th):
        alert, asked, _ = AdaptiveQuestions(sub, g, th, delay, People(), first, base, c).run()
        return f1_of(alert, sub.y)[0], alert != (sub.y == 1), int(asked.sum())

    sub, g, c = part_with_content(d, combined(pm.rare, np.zeros(len(pm.rare))), d.hist, content)
    f1, wrong_off, asked = score(g, OFF)
    best = off = {"eps": None, "threshold": OFF, "F1_tune": f1, "errors": int(wrong_off.sum()), "asked": asked}
    for eps in eps_grid:
        score_of = pm.expand(pm.surprise(pm.probs[name], eps))
        grid = thresholds(d, np.where(pm.rare > 0, 0, score_of), name)  # lưới theo điểm ở dòng mang mẫu đã quen
        sub, g, c = part_with_content(d, combined(pm.rare, score_of), d.hist, content)
        for group in distinct(g, [t for t in grid if t < OFF]).values():
            f1, wrong, asked = score(g, group[0])
            if better(wrong, wrong_off) and (f1, -asked) > (best["F1_tune"], -best["asked"]):
                best = {"eps": eps, "threshold": group[0], "F1_tune": f1, "errors": int(wrong.sum()), "asked": asked}
    return best | {"off": off}


def hybrid_scores(pm: PositionModels, name: str, choice: dict) -> np.ndarray:
    score = np.zeros(len(pm.rare)) if choice["eps"] is None else pm.expand(pm.surprise(pm.probs[name], choice["eps"]))
    return combined(pm.rare, score)
