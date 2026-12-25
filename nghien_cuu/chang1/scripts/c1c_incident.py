"""F1 theo SỰ CỐ so với F1 theo chuỗi trên BGL; mức độ bùng phát; vai trò của tách khoá và hỏi lại.
Sự cố = các dòng xấu cùng mẫu (toàn hệ thống), dòng kế cách dòng trước <= GAP. Biến thể: theo mẫu × midplane; mọi mẫu gộp chung.
Đợt báo giả = các chuỗi lành bị báo, cách nhau <= GAP (gộp như nhau để hai vế đối xứng)."""
from c1c_common import *
from collections import Counter
import pandas as pd
L = lines()
tpl = pd.read_csv("data/interim/bgl/templates.csv").set_index("id").template


def episodes(t, group, gap):
    """Mã đợt cho từng phần tử (t đã sắp trong từng nhóm sau khi lexsort)."""
    o = np.lexsort((t, group))
    new = np.r_[True, (np.diff(group[o]) != 0) | (np.diff(t[o]) > gap)]
    out = np.empty(len(t), int); out[o] = np.cumsum(new) - 1
    return out


for kind in ("global", "node"):
    d, c, ids = data(L, kind)
    f = rare(d)
    q, a, asked, late = run(d, c, f)
    none = seq_max(d, f) >= .5
    ev = np.flatnonzero(d.ev)
    print("=====", kind, "| khoá đã tách:", sum(t.split for t in q.topics.values()), "/", len(q.topics), "khoá; lẫn hai loại câu trả lời:",
          sum(len({v for _, vs in t.answers.values() for v in vs}) > 1 for t in q.topics.values()))
    flat_ids = np.concatenate([ids[i] for i in ev]); seq = np.repeat(ev, [len(ids[i]) for i in ev])
    bad = L["y"][flat_ids] == 1
    bi, bs = flat_ids[bad], seq[bad]
    # mẫu chủ đạo của chuỗi bất thường
    main = {i: Counter(d.seqs[i][d.line_labels[i] == 1].tolist()).most_common(1)[0][0] for i in ev if d.y[i]}
    cm = Counter(main.values()); n = sum(cm.values())
    print("mẫu chủ đạo của chuỗi bất thường (số chuỗi, bị báo):", [(k, v, sum(a[i] for i in main if main[i] == k), str(tpl.get(k))[:45]) for k, v in cm.most_common(6)], "tổng", n, "số mẫu", len(cm))
    order = [k for k, _ in cm.most_common()]
    for m in (1, 2, 3, 5):
        drop = set(order[:m]); keep = np.array([i for i in ev if not d.y[i] or main[i] not in drop])
        print(f"  bỏ {m} mẫu xấu lớn nhất: F1 có hỏi", np.round(f1_of(a[keep], d.y[keep]), 3), "không hỏi", np.round(f1_of(none[keep], d.y[keep])[0], 3))
    # F1 bootstrap: macro theo mẫu
    print("  recall macro theo mẫu:", np.mean([np.mean([a[i] for i in main if main[i] == k]) for k in cm]).round(3))
    for gap in (600, 3600, 6 * 3600, 86400):
        for name, grp in (("mẫu", L["key"][bi]), ("mẫu×midplane", L["key"][bi] * 1000 + L["node"][bi]), ("gộp mọi mẫu", np.zeros(len(bi), int))):
            if gap != 3600 and name != "mẫu":
                continue
            e = episodes(L["t"][bi], grp, gap)
            E = pd.DataFrame({"e": e, "s": bs, "k": L["key"][bi], "t": L["t"][bi]})
            per = E.drop_duplicates(["e", "s"]); size = per.groupby("e").size().sort_values(ascending=False)
            res = {}
            for lab, al, lt in (("có hỏi", a, late), ("không hỏi", none, np.zeros(len(a)))):
                hit = per.assign(a=al[per.s]).groupby("e").a.any()
                intime = per.assign(a=al[per.s] & (lt[per.s] == 0)).groupby("e").a.any()
                fpseq = np.array([i for i in ev if al[i] and not d.y[i]])
                fpe = len(np.unique(episodes(d.end[fpseq], np.zeros(len(fpseq), int), gap))) if len(fpseq) else 0
                # báo giả gộp theo mẫu hiếm gây báo
                tp, fn = int(hit.sum()), int((~hit).sum())
                res[lab] = (round(tp / (tp + fn), 3), "FP đợt", fpe, "F1", round(2 * tp / (2 * tp + fpe + fn), 3), "recall kịp thời", round(intime.mean(), 3), "bỏ sót", fn)
            print(f"gap {gap/3600:.2g}h {name}: {len(size)} sự cố / {len(np.unique(bs))} chuỗi; chuỗi/sự cố trung vị {size.median()}, lớn nhất {size.iloc[0]}, 10 sự cố lớn nhất chiếm {size.iloc[:10].sum()/size.sum():.2f} lượt chuỗi;", res)
            if gap == 3600 and name == "mẫu":
                hit = per.assign(a=a[per.s]).groupby("e").a.any(); k = E.drop_duplicates("e").set_index("e").k
                miss = Counter(k[hit.index[~hit]].tolist())
                print("   sự cố bỏ sót theo mẫu:", [(x, v, int((k == x).sum()), str(tpl.get(x))[:60]) for x, v in miss.most_common(6)])
    # TP nhờ lý do lành
    tp = [i for i in ev if a[i] and d.y[i]]
    lucky = sum(not any(q.truth(i, r) for r in q.reasons(i)) for i in tp)
    print("TP mà mọi lý do cảnh báo đều là mẫu lành (báo đúng nhờ may):", lucky, "/", len(tp))
    fn = [i for i in ev if not a[i] and d.y[i]]
    kn = Counter()
    for i in fn:
        rs = q.reasons(i)
        kn["không có mẫu hiếm" if not rs else "mẫu hiếm bị coi lành, chính mẫu đó xấu ở chuỗi này" if any(q.truth(i, r) for r in rs) else "có mẫu hiếm lành, mẫu xấu không hiếm"] += 1
    print("FN:", dict(kn))
    # hỏi lại định kỳ có đổi kết luận nào không
    rec = [x for x in q.log if x[4] == "hỏi lại"]
    print("hỏi lại định kỳ:", len(rec), "đổi kết luận:", sum(q.truth(x[1], x[2]) != q.truth(q.log[[y[3] for y in q.log].index(x[3])][1], x[2]) for x in rec))
