"""BƯỚC 26a: chấm các cách hỏi có giới hạn số lượt trên BGL (mặc định) hoặc trên ba khối log mới (--final)."""
import argparse
import csv
import gzip
import itertools

import numpy as np

from src.adaptive_questions import People
from src.config import load_config
from src.feedback_novelty import f1_of
from src.hpc_compare import load
from src.hpc_prepare import parse_block
from src.parse_logs import create_template_miner
from src.review_policy import Review, Stream, TimedAdaptive
from src.utils import ensure_dir, get_logger, run_metadata, save_json

log = get_logger(__name__)


def block_range(cfg, system):
    r, h = cfg["review"], cfg["hpc"]
    size = r["block_lines"]
    end = r["raw_lines"][system] // size * size
    start = end - size
    if start < 0 or any(start < (b + 1) * h["block_lines"] and end > b * h["block_lines"]
                        for b in r["scored"][system]):
        raise ValueError("Khối không đủ dài hoặc trùng với đoạn đã chấm")
    return start, end


def prepare(cfg, system):
    start, end = block_range(cfg, system)
    paths = cfg["paths"]
    out = ensure_dir(paths["review_interim"])
    target = out / f"{system}.npz"
    if not target.exists():
        path = paths["hpc_raw"] / cfg["hpc"]["systems"][system]
        with gzip.open(path, "rb") as fh:
            lines = itertools.islice(fh, start, end)
            data, _ = parse_block(lines, create_template_miner(paths["drain_config"]))
            if len(data["t"]) != end - start:
                raise ValueError("Thiếu dòng hoặc định dạng không hợp lệ, không chọn khối khác")
        tmp = target.with_suffix(".part.npz")
        np.savez_compressed(tmp, start=start, end=end, **data)
        tmp.replace(target)
    with np.load(target) as a:
        if int(a["start"]) != start or int(a["end"]) != end or len(a["t"]) != end - start:
            raise ValueError("Dữ liệu đã lưu không khớp khối khóa trước")
    paths["hpc_interim"] = out


class Common:
    def __init__(self, n, p, seed):
        self.wrong = np.random.default_rng(seed).random(n) < p

    def __call__(self, case, bad):
        return bad != bool(self.wrong[case[0][0]])


def metrics(d, alert, late, sent):
    ev = d.ev
    y, a = d.y[ev], alert[ev]
    late_tp = a & (y == 1) & (late[ev] > 0)
    f1, fp, fn = f1_of(a, y)
    strict = f1_of(a & ~late_tp, y)[0]
    if not y.any():
        f1 = strict = float("nan")
    return dict(f1=f1, strict=strict, late=int(late_tp.sum()), fp=fp, fn=fn,
                tune=sent[0], evaluation=sent[1], total=sum(sent))


def diagnostics(model, result):
    unknown = {k for k, rec in model.records.items() if rec.sent == 0}
    d = model.s.d
    fp_unknown = 0
    if unknown:
        false = result[0] & d.ev & (d.y == 0)
        fp_unknown = sum(1 for _, i, keys in model.s.events if false[i] and not unknown.isdisjoint(keys))
    first = len(model.records) - len(unknown)
    assert first + model.confirmations == model.total
    blocked = sum(rec.seen >= model.r["verify_at"] and rec.sent == 1 for rec in model.records.values())
    return dict(first=first, confirmations=model.confirmations, unknown=len(unknown),
                fp_unknown=fp_unknown, blocked=blocked)


def rows(s, scenario):
    cfg, d = s.cfg, s.d
    r, p = cfg["review"], cfg["adaptive"]["error_rate"]
    n = int(d.flat.max()) + 1
    head = dict(scenario=scenario, train_labels=int((~(d.hist | d.ev)).sum()),
                n_eval=int(d.ev.sum()), anomalies=int(d.y[d.ev].sum()),
                days=float(np.ptp(d.end[d.ev]) / 86400))
    for j in range(r["draws"]):
        seed = cfg["seed"] + j

        def people():
            if scenario == "common":
                return Common(n, p, seed)
            return People(0 if scenario == "clean" else p, 0, seed)

        def record(name, cap, result, repeats=0):
            return dict(**head, seed=seed, method=name, cap=cap, repeats=repeats,
                        **metrics(d, *result), first=None, confirmations=None, unknown=None, fp_unknown=None, blocked=None)

        # Cùng đáp án hoàn hảo chỉ cần tính một lần. Lịch ngẫu nhiên luôn thay theo hạt.
        if scenario != "clean" or j == 0:
            counts = {}
            model = TimedAdaptive(s, people())
            a, _, late = model.run()
            yield record("adaptive", -1, (a, late, model.sent))
            for name in ("once", "history"):
                yield record(name, -1, Review(s, people(), name).run())
        for cap in r["caps"]:
            if scenario != "clean" or j == 0:
                yield record("once", cap, Review(s, people(), "once", cap).run())
                selected = Review(s, people(), "select", cap)
                chosen = selected.run()
                counts[cap] = chosen[-1]
                yield record("select", cap, chosen) | diagnostics(selected, chosen)
            plan, extra = s.random_plan(counts[cap], np.random.SeedSequence([seed, 1]))
            result = Review(s, people(), "random", cap, plan).run()
            assert result[-1] == counts[cap], "Lượt hỏi không khớp từng phần"
            yield record("random", cap, result, extra)
        cap = r["primary"]
        if scenario != "clean" or j == 0:
            split = Review(s, people(), "reserve", cap)
            allocated = split.run()
            budget = allocated[-1]
            yield record("reserve", cap, allocated) | diagnostics(split, allocated)
        plan, extra = s.random_plan(budget, np.random.SeedSequence([seed, 1]))
        paired = Review(s, people(), "random", cap, plan).run()
        assert paired[-1] == budget
        yield record("random_reserve", cap, paired, extra)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="configs/config_hpc.yaml")
    ap.add_argument("--system")
    ap.add_argument("--kind", choices=["global", "node"])
    ap.add_argument("--scenario")
    ap.add_argument("--final", action="store_true")
    ap.add_argument("--resume", action="store_true")
    args = ap.parse_args()
    cfg = load_config(args.config)
    r = cfg["review"]
    if args.scenario and args.scenario not in r["scenarios"]:
        ap.error("Kịch bản không có trong cấu hình")
    out = ensure_dir(cfg["paths"]["review_results"] / ("final" if args.final else "dev"))
    if args.system and (not args.final or args.system not in cfg["hpc"]["systems"]):
        ap.error("Chỉ chọn hệ thống hợp lệ cho phép chấm cuối")
    systems = [args.system] if args.system else cfg["hpc"]["systems"]
    for system in systems if args.final else ["BGL"]:
        if args.final:
            prepare(cfg, system)
        for kind in [args.kind] if args.kind else ["global", "node"]:
            s = None
            for scenario in [args.scenario] if args.scenario else r["scenarios"]:
                path = out / f"{system}_{kind}_{scenario}.csv"
                if path.exists() and args.resume:
                    continue
                if s is None:
                    d, c, _, _ = load(cfg, system, kind)
                    if not d.ev.any() or not d.hist.any():
                        raise ValueError("Thiếu chuỗi để thực hiện phép chia")
                    s = Stream(d, c, cfg)
                log.info("Đang chấm %s", path.name)
                save_json(run_metadata(cfg), path.with_suffix(".json"))
                tmp = path.with_suffix(".part")
                with tmp.open("w", newline="") as f:
                    for index, row in enumerate(rows(s, scenario)):
                        if index == 0:
                            writer = csv.DictWriter(f, fieldnames=["system", "kind", *row])
                            writer.writeheader()
                        writer.writerow(dict(system=system, kind=kind, **row))
                tmp.replace(path)
                log.info("Đã ghi %s", path.name)


if __name__ == "__main__":
    main()
