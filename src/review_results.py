"""BƯỚC 26b: tổng hợp kết quả bước 26a, đánh giá theo tiêu chí đã khoá, so từng cặp chạy và vẽ đường ngân sách."""
import argparse

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from src.config import load_config


def read_all(cfg, final):
    out = cfg["paths"]["review_results"] / ("final" if final else "dev")
    r, cells = cfg["review"], []
    for system in cfg["hpc"]["systems"] if final else ["BGL"]:
        for kind in ("global", "node"):
            for sc in r["scenarios"]:
                path = out / f"{system}_{kind}_{sc}.csv"
                x = pd.read_csv(path)
                assert x.system.eq(system).all() and x.kind.eq(kind).all() and x.scenario.eq(sc).all()
                assert not x.duplicated(["method", "cap", "seed"]).any()
                n = 1 if sc == "clean" else r["draws"]
                expected = {(m, -1): n for m in ("adaptive", "once", "history")}
                for cap in r["caps"]:
                    for m in ("once", "select", "random"):
                        expected[m, cap] = r["draws"] if m == "random" else n
                expected["reserve", r["primary"]] = n
                expected["random_reserve", r["primary"]] = r["draws"]
                assert x.groupby(["method", "cap"]).size().to_dict() == expected
                assert (x.total == x.tune + x.evaluation).all()
                assert ((x.cap < 0) | (x.total <= x.cap)).all()
                for col in ("tune", "evaluation"):
                    z = x[x.method.isin(["random", "select"])].pivot(index=["cap", "seed"],
                                                                      columns="method", values=col)
                    ref = z["select"] if sc != "clean" else z.groupby(level=0)["select"].transform("first")
                    assert z["random"].eq(ref).all()
                    pair = x[x.method.isin(["reserve", "random_reserve"])].pivot(
                        index="seed", columns="method", values=col)
                    ref2 = pair.reserve if sc != "clean" else pair.reserve.iloc[0]
                    assert pair.random_reserve.eq(ref2).all()
                models = x[x.method.isin(["select", "reserve"])]
                assert (models.total == models["first"] + models.confirmations).all()
                assert (models.fp_unknown <= models.fp).all()
                assert (x[x.method == "reserve"].confirmations <= r["primary"] * r["confirm_max_pct"] // 100).all()
                assert x.loc[x.anomalies > 0, ["f1","strict"]].notna().all().all()
                cells.append(x)
    return out, pd.concat(cells, ignore_index=True)


def summarize(x, r):
    def p5(v):
        return v.quantile(.05)

    keys = ["system", "kind", "scenario", "method", "cap"]
    return x.groupby(keys, as_index=False).agg(
        n=("seed", "size"), f1=("f1", "median"), mean=("f1", "mean"), p5=("f1", p5),
        minimum=("f1", "min"), low=("f1", lambda v: int((v < r["low_f1"]).sum())),
        strict=("strict", "median"), strict_p5=("strict", p5), late=("late", "median"),
        fp=("fp", "median"), fn=("fn", "median"), tune=("tune", "median"),
        evaluation=("evaluation", "median"), total=("total", "median"), repeats=("repeats", "sum"),
        first=("first", "median"), confirmations=("confirmations", "median"), unknown=("unknown", "median"),
        fp_unknown=("fp_unknown", "median"), blocked=("blocked", "median"),
        anomalies=("anomalies", "first"), train_labels=("train_labels", "first"), days=("days", "first"))


def verdict(summary, r, method="select", random_method="random"):
    rows = []
    for (system, kind, sc), cell in summary.groupby(["system", "kind", "scenario"]):
        table = cell.set_index(["method", "cap"])
        a, b = table.loc[("adaptive", -1)], table.loc[("once", -1)]
        c, rand = (table.loc[(m, r["primary"])] for m in (method, random_method))
        saving = 1 - c.total / a.total if a.total else float("nan")
        checks = dict(cost_ok=saving >= r["min_saving"], f1_ok=c.f1 >= a.f1 - r["median_loss"],
                      strict_ok=c.strict >= a.strict - r["median_loss"], p5_ok=c.p5 >= a.p5 - r["p5_loss"],
                      random_ok=c.f1 >= rand.f1, once_ok=sc != "iid" or c.p5 > b.p5)
        rows.append(dict(system=system, kind=kind, scenario=sc, saving=saving, delta=c.f1-a.f1,
                         delta_strict=c.strict-a.strict, delta_p5=c.p5-a.p5, **checks,
                         passed=all(checks.values()) if c.anomalies else None))
    return pd.DataFrame(rows)


def compare(x, r):
    """So select với reserve ở cùng trần, từng lần chạy: bao nhiêu lần có ít nhất một chỉ số khác nhau."""
    cols = ["f1", "strict", "late", "fp", "fn", "total", "evaluation", "tune", "first", "confirmations",
            "fp_unknown", "unknown", "blocked"]
    rows = []
    for (system, kind, sc), cell in x[x.cap == r["primary"]].groupby(["system", "kind", "scenario"]):
        old, new = (cell[cell.method == m].set_index("seed")[cols] for m in ("select", "reserve"))
        rows.append(dict(system=system, kind=kind, scenario=sc, runs=len(old),
                         changed=int((old != new).any(axis=1).sum()), f1_changed=int((old.f1 != new.f1).sum()),
                         saved=(old.total - new.total).median(), distinct=(new["first"] + new.unknown).iloc[0],
                         hit_total=int((new.total == r["primary"]).sum()),
                         hit_confirm=int((new.confirmations == r["primary"] * r["confirm_max_pct"] // 100).sum()),
                         fp_sum=new.fp.sum(), fp_with_unknown_sum=new.fp_unknown.sum(), unknown=new.unknown.median(),
                         max_confirm=new.confirmations.max(), min_confirm=new.confirmations.min()))
    return pd.DataFrame(rows)


def plot(summary, r, system, sc, out):
    labels = {"clean": "Trả lời đúng", "iid": "Sai độc lập 5% mỗi phiếu",
              "common": "Cả nhóm cùng sai ở 5% mẫu theo xác suất"}
    methods = [("select", "Xác nhận theo số chuỗi", "#007769", "o"),
               ("once", "Hỏi một lần, có gộp", "#2853ad", "^"),
               ("random", "Ngẫu nhiên cùng số lượt", "#be5517", "s")]
    columns = [("f1", "F1"), ("strict", "F1 đúng hạn"), ("late", "Số chuỗi xấu báo muộn"),
               ("total", "Lượt hỏi cả hai phần")]
    fig, axes = plt.subplots(2, 4, figsize=(17, 8.7))
    fig.subplots_adjust(left=.073, right=.98, bottom=.15, top=.78, wspace=.27, hspace=.42)
    fig.text(.032, .935, f"{system}    /    {labels[sc]}", fontsize=22, weight="bold", color="#152d42")
    for row, kind in enumerate(["global", "node"]):
        part = summary[(summary.kind == kind) & (summary.system == system) & (summary.scenario == sc)]
        ref = part[part.method == "adaptive"].iloc[0]
        for ax, (key, label) in zip(axes[row], columns):
            ax.axvline(r["primary"], color="#9eabb6", lw=1.2, ls=":")
            for name, title, color, marker in methods:
                frame = part[(part.method == name) & (part.cap >= 0)].sort_values("cap")
                ax.plot(frame.cap, frame[key], label=title, c=color, marker=marker,
                        lw=2.7 if name == "select" else 1.7, ms=6, mfc="white" if name == "random" else color,
                        zorder=5 if name == "select" else 3, ls=":" if key == "total" and name == "random" else "-")
                if key == "f1" and name == "select" and sc != "clean":
                    ax.fill_between(frame.cap, frame.p5, frame.f1, color=color, alpha=.14)
            dot = part[part.method == "reserve"].iloc[0]
            ax.scatter([r["primary"]], [dot[key]], s=150, facecolors="none", edgecolors="#a12b78",
                       linewidths=2.1, marker="D", label="Dành lượt cho mẫu mới", zorder=8)
            ax.axhline(ref[key], c="#483956", label="Hiện tại, không trần", ls="--", lw=1.8, zorder=4)
            ax.set_title(label, loc="left", fontsize=12, pad=10, weight="bold")
            ax.grid(axis="y", color="#e2e7ea", lw=.8)
            ax.spines[["top", "right", "left"]].set_visible(False)
            ax.spines["bottom"].set_color("#9ba9b2")
            ax.set_xticks([0, 256, r["primary"], 768, r["caps"][-1]])
            ax.tick_params(length=0, labelsize=9, pad=6)
            if key in ("f1", "strict"):
                ax.set_ylim(0, 1.035)
            else:
                ax.set_ylim(bottom=0)
        axes[row, 0].set_ylabel("Toàn hệ thống" if not row else
                                ("Midplane" if system == "BGL" else "Theo máy"), weight="bold", labelpad=12)
    fig.legend(*axes[0, 0].get_legend_handles_labels(), loc="upper left", bbox_to_anchor=(.025,.914),
               ncol=5, frameon=False, fontsize=10)
    fig.text(.52, .068, "Trần tổng lượt hỏi trong phần hiệu chỉnh và phần chấm", ha="center", fontsize=11)
    note = "Các đường biểu diễn trung vị. Đường dọc đánh dấu mốc chính. Ngẫu nhiên khớp số lượt của xác nhận theo số chuỗi."
    if sc != "clean":
        note += " Vùng xanh biểu diễn P5 đến trung vị F1 của đường xanh."
    fig.text(.032, .018, note, fontsize=10, color="#364c60")
    fig.savefig(out / f"{system}_{sc}.png", dpi=155)
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="configs/config_hpc.yaml")
    ap.add_argument("--final", action="store_true")
    args = ap.parse_args()
    cfg = load_config(args.config)
    out, x = read_all(cfg, args.final)
    r = cfg["review"]
    summary = summarize(x, r)
    summary.to_csv(out / "summary.csv", index=False)
    v = verdict(summary, r)
    v.to_csv(out / "verdict.csv", index=False)
    allocated = verdict(summary, r, "reserve", "random_reserve")
    allocated.to_csv(out / "verdict_reserve.csv", index=False)
    print(allocated.to_string(index=False))
    compare(x, r).to_csv(out / "comparison.csv", index=False)
    for system in summary.system.unique():
        for sc in r["scenarios"]:
            plot(summary, r, system, sc, out)


if __name__ == "__main__":
    main()
