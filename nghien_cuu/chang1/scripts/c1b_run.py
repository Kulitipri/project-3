"""Đối chứng cùng số lượt hỏi, thiết kế ở mục 0 của B_doi_chung.md. Kết quả: c1b_ket_qua.csv, c1b_ket_qua.json"""
import json
import time

import pandas as pd
from c1b_common import *
from src.adaptive_questions import AdaptiveQuestions, People
from src.feedback_novelty import day_bootstrap, simulate as src_simulate
from src.feedback_robustness import Operator

SEEDS = 50
OUT = pathlib.Path(__file__).parent
rows, extra = [], {}


def add(r):
    rows.append(r)
    print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items() if k in ("kind", "name", "default", "frac", "F1", "FP", "FN", "asked_eval", "alerts", "F1_inc", "R_inc", "P_inc")}, flush=True)


def summarize(list_of, **info):
    t = pd.DataFrame(list_of)
    m = t.median(numeric_only=True).to_dict()
    add({**info, **m, "F1_mean": t.F1.mean(), "F1_p5": t.F1.quantile(.05), "F1_p95": t.F1.quantile(.95), "F1_max": t.F1.max(), "draws": len(t)})


class Kinds(AdaptiveQuestions):
    """A4 có đếm loại lượt hỏi (chỉ ghi sổ, không đổi hành vi)."""
    def __init__(self, *a):
        super().__init__(*a)
        self.log = []

    def ask(self, t, i, reason, key):
        tp = self.topics[key]
        if key[1:] and not tp.answers:
            kind = "tách khoá, người 1" if not any(x[1] == key for x in self.log) else "tách khoá, người 2"
        elif not tp.answers:
            kind = "người 1" if not any(x[1] == key for x in self.log) else "người 2"
        elif i in tp.answers:
            kind = "hỏi lại do mâu thuẫn"
        else:
            kind = "hỏi lại khi gấp 10"
        self.log.append((kind, key, i, t))
        super().ask(t, i, reason, key)


for kind in ("global", "node"):
    t0 = time.time()
    d, content = load(kind)
    f = rare_flat(d)
    ev = Events(d, f)
    n, P = len(d.seqs), ev.patterns
    days = np.ptp(d.end[d.ev]) / DAY
    x = extra[kind] = {"n": n, "n_eval": int(d.ev.sum()), "anomaly_eval": int(d.y[d.ev].sum()), "days_eval": days, "new_patterns": len(P),
                       "first_in_eval": int(sum(d.ev[ev.first[k]] for k in P)), "events": sum(len(ev.rs[i]) for i in ev.order), "cand_eval": int(d.ev[ev.order].sum())}
    print(kind, x, f"{time.time()-t0:.0f}s", flush=True)
    A0 = simulate(ev, never)
    E1 = simulate(ev, never, "first")
    A2, A3 = simulate(ev, once, hold=False), simulate(ev, once)
    # kiểm tra bộ mô phỏng trùng kho mã
    for mine, hold in ((A2, False), (A3, True)):
        ref = src_simulate(d, f, 0.5, "mẫu", DAY, True, hold=hold)
        assert all(np.array_equal(p, q) for p, q in zip(mine, ref))
    assert np.array_equal(A0[0], (np.maximum.reduceat(f, d.off[:-1]) >= .5) & (d.hist | d.ev))
    assert np.array_equal(E1[0], simulate(ev, once, delay=INF)[0]) and np.array_equal(A0[0], simulate(ev, once, delay=INF, hold=False)[0])
    aq = Kinds(d, f, 0.5, DAY, People(), 2, 10, content)
    A4 = aq.run()
    A4 = tuple(z.copy() for z in A4)
    A3x = src_simulate(d, f, 0.5, "mẫu", DAY, True, hold=True, operator=Operator(0, True, 0, np.random.default_rng(0)))
    E2 = {h: simulate(ev, never, cooldown=h * 3600) for h in (1, 24, 168)}
    add(measure(d, A0, kind=kind, name="A0 không hỏi"))
    add(measure(d, E1, kind=kind, name="E1 không hỏi, báo lần đầu"))
    for h, r in E2.items():
        add(measure(d, r, kind=kind, name=f"E2 không hỏi, im {h} giờ"))
    add(measure(d, A2, kind=kind, name="A2 hỏi 1 người, không gộp"))
    add(measure(d, A3, kind=kind, name="A3 hỏi 1 người, gộp"))
    add(measure(d, A3x, kind=kind, name="A3x hỏi xác nhận 2 người, gộp"))
    add(measure(d, A4, kind=kind, name="A4 tự điều chỉnh"))
    first1 = AdaptiveQuestions(d, f, 0.5, DAY, People(), 1, 10, content).run()
    first1 = tuple(z.copy() for z in first1)
    add(measure(d, first1, kind=kind, name="A4 nhưng first=1 (thăm dò)"))
    for ph, m in (("tune", d.hist), ("eval", d.ev)):
        x[f"A4_loai_{ph}"] = dict(Counter(l[0] for l in aq.log if m[l[2]]))
    x["A4_tach"] = [list(map(str, k)) for k, tp in aq.topics.items() if tp.split]
    # khớp số lượt hỏi theo phần
    events = [(i, k) for i in ev.order for k, _ in ev.rs[i]]
    ph_ev = np.array([d.ev[i] for i, _ in events])
    allseq = {True: np.flatnonzero(d.ev), False: np.flatnonzero(d.hist)}
    rnd_keep = {}
    for tag, ref in (("Q của A4", A4), ("Q của A3", A3)):
        q = {True: int(ref[1][d.ev].sum()), False: int(ref[1][d.hist].sum())}
        for default in ("always", "first"):
            res = []
            for s in range(SEEDS):
                rng = np.random.default_rng(s)
                pick = set()
                for p in (True, False):
                    ix = np.flatnonzero(ph_ev == p)
                    pick |= {events[j] for j in rng.choice(ix, min(q[p], len(ix)), replace=False)}
                r = simulate(ev, lambda i, k, m, st: int((i, k) in pick), default)
                res.append(measure(d, r))
                rnd_keep[kind, tag, default, s] = r[0]
            summarize(res, kind=kind, name=f"R1 ngẫu nhiên trong sự kiện mẫu hiếm, {tag}", default=default)
        # R2: hỏi ngẫu nhiên trên mọi chuỗi
        where = {}
        for i in range(n):
            if d.hist[i] or d.ev[i]:
                for k in np.unique(d.seqs[i]).tolist():
                    where.setdefault(k, []).append(i)
        for default in ("always", "first"):
            res, res_b = [], []
            for s in range(SEEDS):
                rng = np.random.default_rng(1000 + s)
                pick = set()
                for p in (True, False):
                    pick |= set(rng.choice(allseq[p], q[p], replace=False).tolist())
                r = simulate(ev, lambda i, k, m, st: int(i in pick), default)
                asked = np.zeros(n, int)
                asked[list(pick)] = 1
                r = (r[0], asked, r[2])
                res.append(measure(d, r))
                b = r[0].copy()
                known_bad = {}
                for i in pick:
                    for k in set(d.seqs[i][d.line_labels[i] == 1].tolist()):
                        if k not in ev.first:
                            known_bad[k] = min(known_bad.get(k, INF), d.end[i] + DAY)
                for k, t in known_bad.items():
                    w = np.array(where[k])
                    b[w[d.end[w] >= t]] = True
                res_b.append(measure(d, (b, asked, r[2])))
            summarize(res, kind=kind, name=f"R2 ngẫu nhiên mọi chuỗi, {tag}", default=default)
            summarize(res_b, kind=kind, name=f"R2b như R2 + mẫu quen bị báo xấu, {tag}", default=default)
    # tập con mẫu mới theo ngân sách, hỏi tại lần gặp đầu
    df = train_df(d)
    orders = {"C hiếm nhất (số chuỗi train)": sorted(P, key=lambda k: df.get(k, 0)),
              "C* hiếm nhất (tổng luồng, biết tương lai)": sorted(P, key=lambda k: ev.count[k]),
              "D* nhiều nhất (tổng luồng, biết tương lai)": sorted(P, key=lambda k: -ev.count[k])}
    for frac in (.1, .25, .5, .75, 1.0):
        m = round(frac * len(P))
        for default in ("always", "first"):
            for name, o in orders.items():
                sub = set(o[:m])
                add(measure(d, simulate(ev, lambda i, k, c, s: int(s is None and k in sub), default), kind=kind, name=name, frac=frac, default=default))
            res = []
            for s in range(SEEDS if frac < 1 else 1):
                sub = set(np.random.default_rng(s).choice(P, m, replace=False).tolist())
                res.append(measure(d, simulate(ev, lambda i, k, c, st: int(st is None and k in sub), default)))
            summarize(res, kind=kind, name="R3 ngẫu nhiên tập con mẫu mới", frac=frac, default=default)
    for nth in (2, 3, 5, 10):
        for default in ("always", "first"):
            add(measure(d, simulate(ev, lambda i, k, c, s: int(c == nth), default), kind=kind, name=f"D{nth} hỏi khi xuất hiện lần thứ {nth}", default=default))
    # H1: nhãn lịch sử của 40% đầu
    i1 = int(n * cfg["bgl"]["train_frac"])
    seen, bad = set(), set()
    for i in range(i1):
        seen |= set(d.seqs[i].tolist())
        bad |= set(d.seqs[i][d.line_labels[i] == 1].tolist())
    known = {k: k in bad for k in P if k in seen}
    x["H1_da_biet"] = {"mẫu": len(known), "xấu": sum(known.values()), "gặp lần đầu trong eval": int(sum(d.ev[ev.first[k]] for k in known)),
                       "df>=1": sum(df.get(k, 0) >= 1 for k in P)}
    H1 = simulate(ev, once, known=known)
    add(measure(d, H1, kind=kind, name="H1 nhãn lịch sử + hỏi 1 người phần còn lại"))
    H10 = simulate(ev, never, "first", known=known)
    add(measure(d, H10, kind=kind, name="H1 nhãn lịch sử, không hỏi, báo lần đầu"))
    for default in ("always", "first"):
        add(measure(d, simulate(ev, lambda i, k, c, s: int(s is None and d.hist[i]), default), kind=kind, name="H2 chỉ hỏi trong tune", default=default))
    # S: xáo câu trả lời giữa các mẫu
    truth0 = {k: dict(ev.rs[ev.first[k]])[k] for k in P}
    x["mau_xau_luc_hoi"] = int(sum(truth0.values()))
    x["mau_xau_gap_dau_trong_eval"] = int(sum(truth0[k] for k in P if d.ev[ev.first[k]]))
    res = []
    for s in range(SEEDS):
        perm = dict(zip(P, np.random.default_rng(s).permutation([truth0[k] for k in P])))
        res.append(measure(d, simulate(ev, once, answer=lambda i, k, t: bool(perm[k]))))
    summarize(res, kind=kind, name="S câu trả lời xáo trộn, gộp")
    # (g) đảo từng câu trả lời của A3
    g = []
    for k in P:
        flip = simulate(ev, once, answer=lambda i, kk, t: t != (kk == k))
        diff = flip[0] != A3[0]
        i0 = ev.first[k]
        err = lambda a: int((a[d.ev] != (d.y[d.ev] == 1)).sum())
        g.append({"kind": kind, "pattern": k, "in_eval": bool(d.ev[i0]), "bad": truth0[k], "df_train": df.get(k, 0), "events": ev.count[k],
                  "after_answer": sum(1 for i in ev.order if d.end[i] >= d.end[i0] + DAY and any(kk == k for kk, _ in ev.rs[i])),
                  "changed": int(diff.sum()), "changed_eval": int(diff[d.ev].sum()), "err_if_flipped": err(flip[0]) - err(A3[0]),
                  "mixed": len({tt for i in ev.order for kk, tt in ev.rs[i] if kk == k}) > 1})
    G = pd.DataFrame(g)
    G.to_csv(OUT / f"c1b_tung_mau_{kind}.csv", index=False)
    s = {}
    for ph, t in (("tune+eval", G), ("eval", G[G.in_eval])):
        s[ph] = {"câu hỏi": len(t), "mẫu chỉ có 1 chuỗi": int((t.events == 1).sum()), "không xuất hiện lại sau khi có trả lời": int((t.after_answer == 0).sum()),
                 "đảo câu trả lời không đổi quyết định nào": int((t.changed == 0).sum()), "đổi >=1 quyết định": int((t.changed > 0).sum()), "đổi >=1 quyết định eval": int((t.changed_eval > 0).sum()),
                 "đổi >=10": int((t.changed >= 10).sum()), "xấu": int(t.bad.sum()), "xấu và đổi được quyết định": int((t.bad & (t.changed > 0)).sum()), "mẫu lẫn hai loại": int(t.mixed.sum()),
                 "tỉ trọng 5 câu lớn nhất trong tổng quyết định đổi": float(t.changed.nlargest(5).sum() / max(t.changed.sum(), 1))}
    x["g"] = s
    print(json.dumps(x, ensure_ascii=False, indent=1), flush=True)
    med = lambda tag, dft: rnd_keep[kind, tag, dft, int(np.argsort([f1_of(rnd_keep[kind, tag, dft, s][d.ev], d.y[d.ev])[0] for s in range(SEEDS)])[SEEDS // 2])]
    pairs = {"A4-A0": (A4[0], A0[0]), "A3-A0": (A3[0], A0[0]), "E1-A0": (E1[0], A0[0]), "A3-E1": (A3[0], E1[0]), "A4-E1": (A4[0], E1[0]), "A3-E2_24h": (A3[0], E2[24][0]), "A2-A0": (A2[0], A0[0]), "A3-A2": (A3[0], A2[0]), "A4-A3": (A4[0], A3[0]),
             "H1-A3": (H1[0], A3[0]), "H1khonghoi-E1": (H10[0], E1[0])}
    for dft in ("always", "first"):
        pairs[f"A4-R1 trung vị ({dft})"] = (A4[0], med("Q của A4", dft))
        pairs[f"A3-R1 trung vị ({dft})"] = (A3[0], med("Q của A3", dft))
    x["ci"] = day_bootstrap(d, pairs)
    print(json.dumps(x["ci"], ensure_ascii=False), f"{time.time()-t0:.0f}s", flush=True)
    pd.DataFrame(rows).to_csv(OUT / "c1b_ket_qua.csv", index=False)
    json.dump(extra, open(OUT / "c1b_ket_qua.json", "w"), ensure_ascii=False, indent=1)
