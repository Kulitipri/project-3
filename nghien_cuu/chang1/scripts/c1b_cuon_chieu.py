"""8 mốc cuốn chiếu của bước 23 cho các đối chứng (đã định trước), và vài phép thăm dò trên cách chia chính (ghi tham_do=True)."""
import json

import pandas as pd
from c1b_common import *
from src.adaptive_questions import AdaptiveQuestions, People
from src.feedback_robustness import rolling_split

OUT = pathlib.Path(__file__).parent
rows, more = [], {}


def history(d, ev, end, level):
    """Nhãn lịch sử của các chuỗi [0, end). level 'dòng': dùng nhãn dòng; 'chuỗi': chỉ biết mẫu lành vì từng nằm trong chuỗi Normal."""
    ok, bad = set(), set()
    for i in range(end):
        if level == "dòng":
            ok |= set(d.seqs[i].tolist())
            bad |= set(d.seqs[i][d.line_labels[i] == 1].tolist())
        elif d.y[i] == 0:
            ok |= set(d.seqs[i].tolist())
    return {k: k in bad for k in ev.patterns if k in ok}


def r1(d, ev, ref, s, default="first"):
    events = [(i, k) for i in ev.order for k, _ in ev.rs[i]]
    ph, rng, pick = np.array([d.ev[i] for i, _ in events]), np.random.default_rng(s), set()
    for p, m in ((True, d.ev), (False, d.hist)):
        ix = np.flatnonzero(ph == p)
        pick |= {events[j] for j in rng.choice(ix, min(int(ref[1][m].sum()), len(ix)), replace=False)}
    return simulate(ev, lambda i, k, m, st: int((i, k) in pick), default), len({k for _, k in pick})


for kind in ("global", "node"):
    d, content = load(kind)
    n = len(d.seqs)
    f = rare_flat(d)
    ev = Events(d, f)
    i1 = int(n * cfg["bgl"]["train_frac"])
    A3 = simulate(ev, once)
    A4 = tuple(z.copy() for z in AdaptiveQuestions(d, f, 0.5, DAY, People(), 2, 10, content).run())
    x = more[kind] = {"A3 và A4 cùng cảnh báo, cùng độ trễ": bool(np.array_equal(A3[0], A4[0]) and np.array_equal(A3[2], A4[2]))}
    t = [r1(d, ev, A4, s) for s in range(50)]
    x["R1 (Q của A4): số mẫu khác nhau được hỏi, trung vị"] = float(np.median([u for _, u in t]))
    ks = history(d, ev, i1, "chuỗi")
    r = measure(d, simulate(ev, once, known=ks), kind=kind, cut="chính", name="H1c nhãn lịch sử mức chuỗi (chỉ mẫu lành) + hỏi phần còn lại")
    rows.append(r)
    x["H1c số mẫu biết trước"] = len(ks)
    wrong = [k for k in ks if dict(ev.rs[ev.first[k]])[k]]
    x["H1c mẫu coi là lành nhưng lúc gặp đầu là xấu"] = len(wrong)
    kl = history(d, ev, i1, "dòng")
    x["H1 mẫu biết trước khác câu trả lời lúc gặp đầu"] = sum(dict(ev.rs[ev.first[k]])[k] != b for k, b in kl.items())
    x["H1 biết trước lành / xấu"] = [sum(not b for b in kl.values()), sum(kl.values())]
    aq = AdaptiveQuestions  # thăm dò: chỉ báo ở N lần gặp đầu của mỗi mẫu, không hỏi
    for N in (5, 20):
        a, seen = np.zeros(n, bool), Counter()
        for i in ev.order:
            for k, _ in ev.rs[i]:
                seen[k] += 1
                a[i] |= seen[k] <= N
        rows.append(measure(d, (a, np.zeros(n, int), np.zeros(n)), kind=kind, cut="chính", name=f"thăm dò: không hỏi, báo {N} lần gặp đầu"))
    # mẫu lành / xấu lặp bao nhiêu
    tr = {k: dict(ev.rs[ev.first[k]])[k] for k in ev.patterns}
    big = sorted(ev.patterns, key=lambda k: -ev.count[k])[:10]
    x["10 mẫu nhiều nhất"] = [(int(k), ev.count[k], tr[k]) for k in big]
    x["tỉ trọng sự kiện của 10 mẫu"] = sum(ev.count[k] for k in big) / sum(ev.count.values())
    for cut in (.2, .3, .4, .5, .6, .7, .8, .9):
        rolling_split(d, cut, .1, cfg["bgl"]["max_train_sequences"])
        f = rare_flat(d)
        ev = Events(d, f)
        start = round(n * (cut - .1))
        A4 = tuple(z.copy() for z in AdaptiveQuestions(d, f, 0.5, DAY, People(), 2, 10, content).run())
        res = {"A0": simulate(ev, never), "E1": simulate(ev, never, "first"), "E2 24 giờ": simulate(ev, never, cooldown=DAY), "A2": simulate(ev, once, hold=False),
               "A3": simulate(ev, once), "A4": A4, "H1": simulate(ev, once, known=history(d, ev, start, "dòng")),
               "H1c": simulate(ev, once, known=history(d, ev, start, "chuỗi")), "H1 không hỏi": simulate(ev, never, "first", known=history(d, ev, start, "dòng"))}
        for name, r in res.items():
            rows.append(measure(d, r, kind=kind, cut=cut, name=name))
        for dft in ("first", "always"):
            m = pd.DataFrame([measure(d, r1(d, ev, A4, s, dft)[0]) for s in range(20)]).median().to_dict()
            rows.append({"kind": kind, "cut": cut, "name": f"R1 {dft}", **m})
    pd.DataFrame(rows).to_csv(OUT / "c1b_cuon_chieu.csv", index=False)
json.dump(more, open(OUT / "c1b_them.json", "w"), ensure_ascii=False, indent=1)
print(json.dumps(more, ensure_ascii=False, indent=1))
t = pd.DataFrame(rows)
print(t[t.cut == "chính"][["kind", "name", "F1", "FP", "FN", "asked_eval", "asked_total", "F1_inc"]].round(3).to_string())
r = t[t.cut != "chính"]
print(r.pivot_table(index=["kind", "name"], columns="cut", values="F1").round(3).to_string())
print(r.groupby(["kind", "name"])[["F1", "F1_inc", "FP", "FN", "asked_eval", "asked_day"]].agg({"F1": "mean", "F1_inc": "mean", "FP": "sum", "FN": "sum", "asked_eval": "sum", "asked_day": "mean"}).round(3).to_string())
