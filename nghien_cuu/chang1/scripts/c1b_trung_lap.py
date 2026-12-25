"""Thăm dò: khác biệt A3/A4 theo phần; câu hỏi trùng nhau; phần câu hỏi nằm trong eval mà không sinh quyết định, theo loại lượt."""
from c1b_common import *
from src.adaptive_questions import AdaptiveQuestions, People

for kind in ("global", "node"):
    d, content = load(kind)
    f = rare_flat(d)
    ev = Events(d, f)
    A3 = simulate(ev, once)
    A4 = AdaptiveQuestions(d, f, 0.5, DAY, People(), 2, 10, content).run()
    for ph, m in (("tune", d.hist), ("eval", d.ev)):
        fs = [ev.first[k] for k in ev.patterns if m[ev.first[k]]]
        print(kind, ph, "chuỗi khác cảnh báo A3/A4:", int((A3[0] != A4[0])[m].sum()), "khác độ trễ:", int((A3[2] != A4[2])[m].sum()), "| mẫu", len(fs), "chuỗi được hỏi", len(set(fs)),
              "| câu nằm chung chuỗi với câu khác", sum(c for c in Counter(fs).values() if c > 1))
        days = Counter((d.end[ev.first[k]] // DAY) for k in ev.patterns if m[ev.first[k]])
        print("   mẫu mới mỗi ngày: lớn nhất", max(days.values()), "số ngày có hỏi", len(days), "tỉ trọng 5 ngày đông nhất", round(sum(sorted(days.values())[-5:]) / len(fs), 2))
    where = {}
    for i in ev.order:
        for k, _ in ev.rs[i]:
            where.setdefault(k, []).append(i)
    sets = Counter(tuple(v) for v in where.values())
    print("   mẫu có tập chuỗi trùng khít với mẫu khác:", sum(c for c in sets.values() if c > 1), "thành", sum(1 for c in sets.values() if c > 1), "nhóm")
    first = {}
    for k in ev.patterns:
        first.setdefault(ev.first[k], []).append(dict(ev.rs[ev.first[k]])[k])
    g = [v for v in first.values() if len(v) > 1]
    print("   chuỗi có >1 câu hỏi:", len(g), "trong đó các câu cùng đáp án:", sum(len(set(v)) == 1 for v in g))
