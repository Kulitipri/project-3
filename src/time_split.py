"""
Ranh giới thời gian dùng chung cho mọi bước "chọn trên tune, chấm trên eval" (sửa 08/12/2026).

Lớp lỗi: tune/eval được chia theo lúc phiên BẮT ĐẦU, trong khi nội dung đầy đủ và nhãn của một phiên chỉ có khi phiên
KẾT THÚC. Phiên HDFS sống hàng giờ: ở tune_mode earliest, eval bắt đầu ở giờ 3,57 nhưng 54.541/56.928 phiên tune kết
thúc sau mốc đó (muộn nhất giờ 14,37). Cấu hình dùng cho eval vì thế được chọn bằng thông tin chưa có ở thời điểm dùng.

Quy tắc: mốc khoá cấu hình T = lúc kết thúc muộn nhất của mọi phiên dùng để học hoặc chọn (train, val, tune).
  - tune: các phiên dùng để chọn (đều kết thúc <= T theo định nghĩa của T);
  - eval: chỉ các phiên BẮT ĐẦU từ T (mọi cảnh báo, kể cả cảnh báo giữa phiên, đều sau khi cấu hình đã khoá);
  - phiên không thuộc tune và bắt đầu trước T (vắt ngang mốc): vẫn nằm trong luồng (các bước phát lại log vẫn thấy chúng)
    nhưng không được chấm và không được dùng để chọn.
Chỉ áp dụng cho tune_mode earliest. tune_mode random (tune rải khắp log) và cách chia random (train rải khắp log) vốn
không nhân quả: giữ làm đối chứng tham khảo, eval = phần còn lại như cũ; với chia random, T chỉ tính theo tune.

Số giờ để quy FP về mỗi giờ: khung thời gian bắt đầu của tập × tỉ lệ phiên của tập trong khung đó (subset_hours).
Trước đây là (tổng số giờ của luồng) × (tỉ lệ số phiên), sai khi lưu lượng đổi theo thời gian.
"""
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd


@lru_cache(maxsize=2)
def _times(context_path: str) -> pd.DataFrame:
    ctx = pd.read_pickle(context_path)
    return pd.DataFrame({"t0": ctx.EventTimes.map(lambda t: float(t[0])).to_numpy(),
                         "t_end": ctx.EventTimes.map(lambda t: float(t[-1])).to_numpy()}, index=ctx.BlockId.to_numpy())


def session_times(context_path: Path, block_ids) -> tuple[np.ndarray, np.ndarray]:
    """(t0, t_end) theo giây của từng block, đúng thứ tự block_ids."""
    t = _times(str(context_path)).reindex(list(block_ids))
    if t.isna().any().any():
        raise ValueError("Có block không có trong block_context")
    return t.t0.to_numpy(), t.t_end.to_numpy()


def split_masks(t0: np.ndarray, t_end: np.ndarray, n_tune: int, mode: str, seed: int,
                learn_end: float | None) -> tuple[np.ndarray, np.ndarray, float | None]:
    """
    (is_tune, is_eval, T). Phiên phải được sắp theo lúc bắt đầu. learn_end: lúc kết thúc muộn nhất của train/val
    (None nếu train không theo thời gian). T = None khi tune_mode random (không có mốc nhân quả).
    """
    n = len(t0)
    if mode == "earliest":
        is_tune = np.arange(n) < n_tune
        lock = float(max(t_end[is_tune].max(), learn_end if learn_end is not None else -np.inf))
        return is_tune, ~is_tune & (t0 >= lock), lock
    if mode != "random":
        raise ValueError(f"tune_mode không hợp lệ: {mode}")
    is_tune = np.zeros(n, dtype=bool)
    is_tune[np.random.default_rng(seed).choice(n, n_tune, replace=False)] = True
    return is_tune, ~is_tune, None


def subset_hours(t0_all: np.ndarray, mask: np.ndarray) -> float:
    """
    Số giờ luồng log mà tập `mask` đại diện: độ dài khung thời gian bắt đầu của tập × (số phiên của tập / số phiên của
    cả luồng bắt đầu trong khung đó). Tập liền khối theo thời gian → tỉ lệ = 1; mẫu ngẫu nhiên 10% → 10% khung.
    """
    if not mask.any():
        return float("nan")
    lo, hi = t0_all[mask].min(), t0_all[mask].max()
    in_window = (t0_all >= lo) & (t0_all <= hi)
    return float((hi - lo) / 3600 * mask.sum() / in_window.sum())


def describe(t0: np.ndarray, t_end: np.ndarray, y: np.ndarray, is_tune: np.ndarray, is_eval: np.ndarray,
             lock: float | None) -> dict:
    """Tóm tắt để ghi vào JSON kết quả: mốc khoá, cỡ các phần, số giờ."""
    gap = ~is_tune & ~is_eval
    return {"lock_hour": None if lock is None else lock / 3600,
            "tune": {"sessions": int(is_tune.sum()), "anomalies": int(y[is_tune].sum()), "hours": subset_hours(t0, is_tune),
                     "last_end_hour": float(t_end[is_tune].max() / 3600)},
            "eval": {"sessions": int(is_eval.sum()), "anomalies": int(y[is_eval].sum()), "hours": subset_hours(t0, is_eval)},
            "excluded_straddling": {"sessions": int(gap.sum()), "anomalies": int(y[gap].sum())}}
