"""
BƯỚC 24a (tuần 9) — Đọc ba log siêu máy tính Liberty, Spirit, Thunderbird (USENIX CFDR) theo cùng định dạng của bước 16a.

Cột đầu là nhãn ('-' = bình thường). Mỗi hệ thống dùng MỘT đoạn 10 triệu dòng liền nhau, là đoạn đầu tiên thoả điều kiện cố định trong
config: đủ dòng cảnh báo, cảnh báo có ở ít nhất 6/10 phần, có cảnh báo ở phần tune và ở mỗi nửa của eval, và cảnh báo chiếm dưới một nửa
số dòng. Quy tắc chỉ dùng cột nhãn và được viết trước khi xem thống kê nhãn của các log này.

Output: data/interim/hpc4/<hệ thống>.npz (t, node, key = mã mẫu Drain, content = mã nội dung, y), <hệ thống>_templates.csv, blocks.json
Chạy: python -m src.hpc_prepare --config configs/config_hpc.yaml   (thêm --later để lấy các đoạn cho bước 25)
"""
import argparse
import gzip
import itertools
import re

import numpy as np
import pandas as pd

from src.config import load_config
from src.parse_logs import create_template_miner
from src.utils import ensure_dir, get_logger, load_json, save_json

logger = get_logger(__name__)
VARIABLE = re.compile(r"\S*[\d/]\S*")  # từ chứa chữ số hoặc dấu / là tham số, không thuộc nội dung


def qualifies(alert: np.ndarray, h: dict) -> bool:
    parts = [int(p.sum()) for p in np.array_split(alert, 10)]
    return (len(alert) == h["block_lines"] and sum(parts) >= h["min_alert_lines"] and sum(p > 0 for p in parts) >= h["min_parts_with_alerts"]
            and parts[4] > 0 and sum(parts[5:7]) > 0 and sum(parts[8:]) > 0 and alert.mean() < 0.5)


def choose_block(path, h: dict) -> tuple[int, list[dict]]:
    log = []
    with gzip.open(path, "rb") as f:
        for b in range(h["max_blocks"]):
            alert = np.fromiter((not line.startswith(b"- ") for line in itertools.islice(f, h["block_lines"])), bool)
            log.append({"block": b, "lines": len(alert), "alerts_by_tenth": [int(p.sum()) for p in np.array_split(alert, 10)]})
            logger.info("%s %s", path.name, log[-1])
            if qualifies(alert, h):
                return b, log
            if len(alert) < h["block_lines"]:
                break
    raise ValueError(f"{path.name}: không có đoạn nào thoả điều kiện")


def later_blocks(path, h: dict, after: int, count: int, min_days: float) -> tuple[list[int], list[dict]]:
    """`count` đoạn đầu tiên thoả cùng quy tắc và dài ít nhất `min_days`, nằm SAU đoạn `after` đã dùng ở bước 24 (bước 25)."""
    found, log = [], []
    with gzip.open(path, "rb") as f:
        for b in itertools.count():
            alert, times = np.zeros(h["block_lines"], bool), []
            n = 0
            for n, line in enumerate(itertools.islice(f, h["block_lines"]), 1):
                alert[n - 1] = not line.startswith(b"- ")
                if n == 1 or n == h["block_lines"]:
                    times.append(int(line.split(b" ", 2)[1]))
            if n < h["block_lines"] or len(found) == count:
                return found, log
            if b > after:
                days = (times[1] - times[0]) / 86400
                log.append({"block": b, "days": days, "alerts_by_tenth": [int(p.sum()) for p in np.array_split(alert, 10)],
                            "used": bool(qualifies(alert, h) and days >= min_days)})
                logger.info("%s %s", path.name, log[-1])
                if log[-1]["used"]:
                    found.append(b)


def content_id(masked: str, ids: dict) -> int:
    return ids.setdefault(VARIABLE.sub("#", masked), len(ids))


def parse_block(lines, miner):
    """lines: các dòng 'nhãn giây ngày máy tháng ngày giờ nguồn nội_dung'. Mã mẫu gán theo thứ tự thời gian."""
    cache, nodes, contents = {}, {}, {}
    mask = miner.masker.mask
    t, n, k, c, y = [], [], [], [], []
    for line in lines:
        p = line.decode("utf-8", "replace").rstrip("\n").split(" ", 8)
        if len(p) < 4 or not p[1].isdigit():
            continue
        masked = mask(re.sub(r"\s+", " ", p[8]).strip() if len(p) > 8 else "")
        if masked not in cache:
            cache[masked] = (miner.drain.add_log_message(masked)[0].cluster_id, content_id(masked, contents))
        key, content = cache[masked]
        t.append(int(p[1])), n.append(nodes.setdefault(p[3], len(nodes))), k.append(key), c.append(content), y.append(p[0] != "-")
    table = pd.DataFrame([(x.cluster_id, x.get_template()) for x in miner.drain.clusters], columns=["id", "template"])
    return dict(t=np.array(t), node=np.array(n), key=np.array(k), content=np.array(c), y=np.array(y, np.int8)), table


def bgl_contents(cfg) -> np.ndarray:
    """Mã nội dung từng dòng của BGL, cùng quy tắc, cùng thứ tự dòng với lines.npz của bước 16a."""
    mask, cache, ids, out = create_template_miner(cfg["paths"]["drain_config"]).masker.mask, {}, {}, []
    with open(cfg["paths"]["bgl_raw"], errors="replace") as f:
        for line in f:
            p = line.rstrip("\n").split(" ", 9)
            text = re.sub(r"\s+", " ", p[9]).strip() if len(p) > 9 else ""
            if text not in cache:
                cache[text] = content_id(mask(text), ids)
            out.append(cache[text])
    return np.array(out)


def save_block(cfg, name: str, path, b: int) -> dict:
    h, out = cfg["hpc"], cfg["paths"]["hpc_interim"]
    with gzip.open(path, "rb") as f:
        block = itertools.islice(f, b * h["block_lines"], (b + 1) * h["block_lines"])
        data, table = parse_block(block, create_template_miner(cfg["paths"]["drain_config"]))
    np.savez_compressed(out / f"{name}.npz", **data)
    table.to_csv(out / f"{name}_templates.csv", index=False)
    info = {"lines": len(data["t"]), "templates": len(table), "contents": int(data["content"].max() + 1), "nodes": int(data["node"].max() + 1),
            "days": float(np.ptp(data["t"]) / 86400), "time_goes_back": int((np.diff(data["t"]) < 0).sum())}
    logger.info("%s: %s", name, info)
    return info


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="configs/config_hpc.yaml")
    ap.add_argument("--later", action="store_true", help="bước 25: lấy các đoạn kế tiếp chưa dùng (cần chạy bước 24a trước)")
    args = ap.parse_args()
    cfg = load_config(args.config)
    h, out, blocks = cfg["hpc"], ensure_dir(cfg["paths"]["hpc_interim"]), {}
    if args.later:
        first = load_json(out / "blocks.json")
        for name, file in h["systems"].items():
            path = cfg["paths"]["hpc_raw"] / file
            found, log = later_blocks(path, h, first[name]["chosen"], cfg["hybrid"]["blocks_per_system"], cfg["hybrid"]["min_days"])
            blocks[name] = {"scan": log, "blocks": {f"{name}_{b}": save_block(cfg, f"{name}_{b}", path, b) for b in found}}
            save_json(blocks, out / "later_blocks.json")
        return
    np.save(out / "bgl_content.npy", bgl_contents(cfg))
    for name, file in h["systems"].items():
        path = cfg["paths"]["hpc_raw"] / file
        b, log = choose_block(path, h)
        blocks[name] = {"chosen": b, "scan": log} | save_block(cfg, name, path, b)
        save_json(blocks, out / "blocks.json")


if __name__ == "__main__":
    main()
