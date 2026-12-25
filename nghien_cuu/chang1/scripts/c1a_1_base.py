"""c1a: tái lập số công bố, nhãn theo mẫu (a), tiên tri theo mẫu (b), F1 nghiêm ngặt (d), sổ lượt hỏi."""
from c1a_common import *
from collections import Counter
from src.feedback_novelty import simulate, seq_max
L = raw_lines()
print("== (a) nhãn theo mẫu / theo nội dung, theo dòng")
n = len(L["y"])
for part, m in (("toàn log", slice(0, n)), ("nửa sau", slice(n // 2, n))):
    y = L["y"][m].astype(int)
    for lvl in ("key", "content"):
        k = L[lvl][m]
        tot, bad = np.bincount(k), np.bincount(k, y)
        mixed = (bad > 0) & (bad < tot)
        maj = np.maximum(bad, tot - bad).sum() / tot.sum()
        # nhãn dòng = nhãn lần xuất hiện đầu của mẫu?
        u, fi = np.unique(k, return_index=True)
        first = np.zeros(k.max() + 1, int); first[u] = y[fi]
        minority = np.minimum(bad, tot - bad)
        # riêng dòng xấu: bao nhiêu dòng xấu nằm ở mẫu có đa số xấu
        badmaj = bad[bad * 2 > tot].sum() / bad.sum()
        print(f"{part:9s} {lvl:8s} số mẫu {int((tot>0).sum())}, chỉ xấu {int(((bad==tot)&(tot>0)).sum())}, chỉ lành {int(((bad==0)&(tot>0)).sum())}, lẫn {int(mixed.sum())}; "
              f"dòng trùng nhãn đa số {maj:.6f}; trùng nhãn lần đầu {np.mean(first[k]==y):.6f}; dòng xấu ở mẫu đa số xấu {badmaj:.4f}")
        if part == "toàn log" and lvl == "key":
            for j in np.argsort(-minority)[:14]:
                print("   lẫn:", j, "tổng", tot[j], "xấu", int(bad[j]))
for kind in ("global", "node"):
    d, content = load(kind, L)
    f, df = rare_score(d)
    ev = d.ev; days = np.ptp(d.end[ev]) / DAY
    i1 = int(len(d.seqs) * .4)
    print(f"\n== {kind}: {len(d.seqs)} chuỗi, train Normal {int((d.y[:i1]==0).sum())}/{i1} (dùng {len(d.train)}), eval {ev.sum()} bất thường {d.y[ev].sum()}, eval {days:.1f} ngày")
    a, q, late = simulate(d, f, .5, "mẫu", DAY, True, hold=True); print("bước 17 hỏi+gộp ", scores(d, a, late), "hỏi eval", q[ev].sum())
    a, q, late = simulate(d, f, .5, "mẫu", DAY, True, hold=False); print("bước 17 hỏi, không gộp", scores(d, a, late))
    none = seq_max(d, f) >= .5
    print("không hỏi", scores(d, none, np.zeros(len(none))))
    for delay in (3600, DAY, 7 * DAY):
        Q, a, asked, late = mechanism(d, f, content, delay=delay)
        print(f"tự điều chỉnh, trễ {delay/3600:.0f}h", scores(d, a, late))
        if delay == DAY:
            t0 = d.end[ev].min(); tt = np.array([b[0] for b in Q.book])
            perday = np.bincount(((tt[(tt >= t0) & (tt <= d.end.max())] - t0) // DAY).astype(int))
            print("  lượt hỏi: tổng", len(tt), "gán cho chuỗi eval", asked[ev].sum(), "gán cho tune", asked[d.hist].sum(), "đặt trong giờ eval", int(((tt >= t0) & (tt <= d.end.max())).sum()), "đặt sau dòng cuối", int((tt > d.end.max()).sum()),
                  f"| /ngày eval {asked[ev].sum()/days:.2f}, ngày nhiều nhất {perday.max()}, trung vị {np.median(perday)}; tune {asked[d.hist].sum()/(np.ptp(d.end[d.hist])/DAY):.2f}/ngày")
            print("  số khoá", len(Q.topics), "mức nội dung", sum(len(k) == 2 for k in Q.topics), "tách", sum(t.split for t in Q.topics.values()), "hỏi theo lý do: lần đầu", 2 * len(Q.topics), "thêm", len(tt) - 2 * len(Q.topics))
            tp = a & ev & (d.y == 1)
            c = Counter()
            for i in np.flatnonzero(tp):
                bad = [r for r in Q.reasons(i) if Q.truth(i, r)]
                c[bad[0] if bad else None] += 1
            first_tp = sum(1 for i in np.flatnonzero(tp) if asked[i] > 0)
            print("  TP eval", tp.sum(), "| TP ở chuỗi có đặt câu hỏi", first_tp, "| mẫu xấu gánh TP (top 5)", c.most_common(5), "số mẫu xấu", len(c))
            fn = ~a & ev & (d.y == 1); c = Counter()
            for i in np.flatnonzero(fn):
                for r in np.unique(d.seqs[i][d.line_labels[i] == 1]): c[int(r)] += 1
            print("  FN eval", fn.sum(), "mẫu của dòng xấu:", c.most_common(5), "df train", [int(df[r]) for r, _ in c.most_common(5)])
            # trễ từ dòng xấu đầu tiên tới lúc chuỗi kết thúc
    # (b) tiên tri theo mẫu
    lab = np.concatenate(d.line_labels).astype(int); own = np.repeat(np.arange(len(d.seqs)), np.diff(d.off))
    def seqany(v): return np.logical_or.reduceat(v, d.off[:-1])
    for lvl, code in (("mẫu", d.flat), ("nội dung", np.concatenate(content))):
        for src, m in (("cả log", np.ones(len(lab), bool)), ("chỉ eval", ev[own])):
            tot, bad = np.bincount(code[m], minlength=code.max() + 1), np.bincount(code[m], lab[m], minlength=code.max() + 1)
            for rule, tb in (("đa số", bad * 2 > tot), ("có ít nhất 1 dòng xấu", bad > 0)):
                print(f"(b) tiên tri theo {lvl}, nhãn từ {src}, {rule}:", {k: v for k, v in scores(d, seqany(tb[code]), np.zeros(len(d.seqs))).items() if k in ("F1", "FP", "FN")},
                      "| chỉ trên mẫu hiếm:", {k: v for k, v in scores(d, seqany(tb[code] & (f > 0)), np.zeros(len(d.seqs))).items() if k in ("F1", "FP", "FN")})
