"""
BƯỚC 16a — Parse BGL và chia thành chuỗi.

Mỗi dòng BGL có nhãn riêng ('-' = bình thường). Mã mẫu gán theo thứ tự thời gian bằng Drain3 (cluster_id lúc dòng xuất hiện),
nên không dùng thông tin tương lai. Hai cách gom dòng thành chuỗi, chuỗi bất thường khi có ít nhất 1 dòng bất thường:
  - global: cửa sổ `window_lines` dòng liên tiếp của toàn hệ thống, không chồng lấn;
  - node:   các dòng liên tiếp của cùng một midplane (R02-M1; theo từng node thì chuỗi chỉ dài TB 3,3 dòng), ngắt khi cách nhau > `node_gap_sec` hoặc đủ `node_max_lines` dòng.

Output: data/interim/bgl/lines.npz (thời gian, node, mã mẫu, nhãn theo dòng), templates.csv
Chạy: python -m src.bgl_prepare --config configs/config_bgl.yaml
"""
import argparse
import re

import numpy as np
import pandas as pd

from src.config import load_config
from src.parse_logs import create_template_miner
from src.utils import ensure_dir, get_logger

logger = get_logger(__name__)


def parse_lines(path, miner, max_lines: int | None = None):
    """Trả về (giây, mã node, mã mẫu, nhãn 0/1, bảng mẫu). Nhớ kết quả theo nội dung đã che biến để không gọi Drain lặp lại."""
    cache: dict[str, int] = {}
    nodes: dict[str, int] = {}
    t, n, k, y = [], [], [], []
    mask = miner.masker.mask
    with open(path, errors="replace") as f:
        for i, line in enumerate(f):
            if max_lines and i >= max_lines:
                break
            p = line.rstrip("\n").split(" ", 9)
            content = re.sub(r"\s+", " ", p[9]).strip() if len(p) > 9 else ""
            masked = mask(content)
            if masked not in cache:
                cache[masked] = miner.drain.add_log_message(masked)[0].cluster_id
            t.append(int(p[1])), n.append(nodes.setdefault("-".join(p[3].split("-")[:2]), len(nodes))), k.append(cache[masked]), y.append(p[0] != "-")
    table = pd.DataFrame([(c.cluster_id, c.get_template(), c.size) for c in miner.drain.clusters], columns=["id", "template", "distinct_lines"])
    return np.array(t), np.array(n), np.array(k), np.array(y, dtype=np.int8), table


def make_sequences(t, n, k, y, kind: str, bcfg: dict) -> list[tuple[np.ndarray, int, int, int]]:
    """Danh sách (mã mẫu, nhãn, giây bắt đầu, giây kết thúc), sắp theo thời điểm KẾT THÚC."""
    if kind == "global":
        w = bcfg["window_lines"]
        cuts = [np.arange(i, min(i + w, len(k))) for i in range(0, len(k), w)]
    else:
        order = np.argsort(n, kind="stable")
        nn, tt = n[order], t[order]
        new = np.r_[True, (nn[1:] != nn[:-1]) | (tt[1:] - tt[:-1] > bcfg["node_gap_sec"])]
        starts = np.flatnonzero(new)
        cuts = []
        for a, b in zip(starts, np.r_[starts[1:], len(order)]):
            cuts += [order[i : min(i + bcfg["node_max_lines"], b)] for i in range(a, b, bcfg["node_max_lines"])]
    seqs = [(k[c], int(y[c].any()), int(t[c[0]]), int(t[c[-1]])) for c in cuts]
    return sorted(seqs, key=lambda s: s[3])


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="configs/config_bgl.yaml")
    cfg = load_config(ap.parse_args().config)
    out = ensure_dir(cfg["paths"]["bgl_interim"])
    t, n, k, y, table = parse_lines(cfg["paths"]["raw_log"], create_template_miner(cfg["paths"]["drain_config"]), cfg["parse"]["max_lines"])
    np.savez_compressed(out / "lines.npz", t=t, node=n, key=k, y=y)
    table.to_csv(out / "templates.csv", index=False)
    logger.info("BGL: %d dòng, %d mẫu, %.2f%% dòng bất thường, %d midplane", len(k), table.id.nunique(), 100 * y.mean(), n.max() + 1)


if __name__ == "__main__":
    main()
