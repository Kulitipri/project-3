import numpy as np


def episodes(t, group, gap):
    """Mã đợt cho từng phần tử (t đã sắp trong từng nhóm sau khi lexsort)."""
    o = np.lexsort((t, group))
    new = np.r_[True, (np.diff(group[o]) != 0) | (np.diff(t[o]) > gap)]
    out = np.empty(len(t), int); out[o] = np.cumsum(new) - 1
    return out
