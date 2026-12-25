"""c1a phần (2): chi phí nhãn của train/tune, lấy mẫu con, khởi động ở tune, bất biến với nhãn tương lai, quy tắc chọn đoạn, trễ do gom chuỗi."""
from c1a_common import *
import copy
from src.hpc_prepare import qualifies
L = raw_lines()

def run(d, f, content, first=2, preload=None, scope=None):
    q = Logged(d, f, .5, DAY, People(), first, 10, content)
    alert, asked, late = q.run(scope)
    return q, alert, asked, late

def line(name, d, r, days):
    q, a, asked, late = r
    v = scores(d, a, late)
    print(f"  {name:60s} F1={v['F1']:.3f} FP={v['FP']} FN={v['FN']} F1_không_muộn={v['F1_0h']:.3f} | hỏi eval {asked[d.ev].sum()} ({asked[d.ev].sum()/days:.2f}/ngày), hỏi trước eval {asked[~d.ev].sum()}")

for kind in ("global", "node"):
    d, content = load(kind, L); f, df = rare_score(d)
    n = len(d.seqs); i1, i2 = int(n * .4), int(n * .5); days = np.ptp(d.end[d.ev]) / DAY
    start = np.array([r[2] for r in make_sequences(L["t"], L["node"], L["key"], L["y"], kind, CFG["bgl"])])
    print(f"== {kind}")
    normal = np.flatnonzero(d.y[:i1] == 0)
    own = np.repeat(np.arange(n), np.diff(d.off)); lab = np.concatenate(d.line_labels)
    K = len(df)
    in_tr = own < i1
    seen_bad = np.bincount(d.flat[in_tr & (lab == 1)], minlength=K) > 0
    seen_any = np.bincount(d.flat[in_tr], minlength=K) > 0
    _, df_full = rare_score(d, normal)
    print(f"  nhãn train: {i1} chuỗi ({int((d.y[:i1]==1).sum())} xấu bị loại nhờ nhãn), {int(in_tr.sum())} dòng, {np.ptp(d.end[:i1])/DAY:.0f} ngày; tune {i2-i1} chuỗi; mẫu có trong 40% đầu {int(seen_any.sum())}, trong đó {int(seen_bad.sum())} có dòng xấu")
    print(f"  mẫu coi là quen (df>5, bản lấy mẫu con) {int((df>5).sum())}; bản train đủ {int((df_full>5).sum())}")
    r = run(d, f, content); line("chuẩn (như dự án)", d, r, days)
    q = r[0]
    evtopics = {k[0] for t, k, i, m in q.book if d.ev[i]}
    alltopics = {k[0] for k in q.topics}
    for nm, T in (("mọi khoá", alltopics), ("khoá hỏi trong eval", evtopics)):
        T = np.array(sorted(T))
        print(f"    {nm}: {len(T)}; chưa từng có trong 40% đầu {int((~seen_any[T]).sum())}; có trong chuỗi train Normal đủ >5 lần nhưng bị coi hiếm do lấy mẫu con {int((df_full[T]>5).sum())}; "
              f"có 1-5 chuỗi train Normal {int(((df_full[T]>0)&(df_full[T]<=5)).sum())}; chỉ có trong chuỗi train bất thường {int((seen_any[T]&(df_full[T]==0)).sum())}; mẫu có dòng xấu trong 40% đầu {int(seen_bad[T].sum())}")
    # train không dùng nhãn: mọi chuỗi trong 40% đầu, lấy mẫu con như cũ
    al = np.unique(np.linspace(0, i1 - 1, min(20000, i1)).astype(int))
    fu, dfu = rare_score(d, al); line("train KHÔNG lọc nhãn (mọi chuỗi 40% đầu)", d, run(d, fu, content), days)
    bad_t = np.bincount(d.flat[lab == 1], minlength=K) > 0
    print(f"    mẫu có dòng xấu bị học thành quen: {int((bad_t & (dfu>5)).sum())} (bản chuẩn {int((bad_t & (df>5)).sum())})")
    none = np.logical_or.reduceat(fu > 0, d.off[:-1]); print("    không hỏi, train không lọc:", scores(d, none, np.zeros(n))["F1"])
    fl, _ = rare_score(d, normal); line("train đủ, không lấy mẫu con", d, run(d, fl, content), days)
    # không có nhãn nào ngoài câu trả lời: mọi mẫu đều phải hỏi, chạy từ đầu log
    d2 = copy.copy(d); d2.hist = np.zeros(n, bool); d2.hist[:i2] = True
    line("khởi động lạnh: mọi mẫu đều hỏi, chạy từ dòng đầu", d2, run(d2, np.ones(len(d.flat)), content), days)
    d3 = copy.copy(d); d3.hist = np.zeros(n, bool)
    line("không hỏi trước eval (bỏ khởi động ở tune)", d3, run(d3, f, content), days)
    # dùng luôn nhãn dòng của 40% đầu (đã trả tiền) thay vì hỏi lại
    known_good = seen_any & ~seen_bad
    fk = f * ~known_good[d.flat]
    line("tin nhãn train: mẫu 40% đầu chỉ có dòng lành thì không hỏi", d, run(d, fk, content), days)
    # bất biến: đảo mọi nhãn sau mốc T, các cảnh báo gửi trước T + trễ không đổi
    ok = 0; ei = np.flatnonzero(d.ev)
    for frac in (.1, .3, .5, .7, .9):
        T = d.end[ei[int(frac * len(ei))]]
        g = copy.copy(d); fut = d.end > T
        g.y = np.where(fut, 1 - d.y, d.y); g.line_labels = [1 - x if u else x for x, u in zip(d.line_labels, fut)]
        q2 = run(g, f, content)
        s1, s2 = (x[1] & (d.end + x[3] <= T + DAY) & ~fut for x in (r, q2)); ok += bool((s1 == s2).all())
    print(f"  bất biến với nhãn tương lai (đảo mọi nhãn sau mốc): đạt {ok}/5 mốc")
    print("  chuỗi sắp theo lúc kết thúc:", bool((np.diff(d.end) >= 0).all()), "| chuỗi eval bắt đầu trước khi train kết thúc:", int((start[i2:] < d.end[i1 - 1]).sum()), "| chuỗi eval bắt đầu trước lúc tune kết thúc:", int((start[i2:] < d.end[i2 - 1]).sum()))
    # trễ từ dòng xấu đầu tiên tới lúc chuỗi kết thúc: không được tính vào `late`
    raw_t = [None] * n
    T = make_sequences(L["t"], L["node"], L["t"], L["y"], kind, CFG["bgl"])
    w = np.array([d.end[i] - T[i][0][np.argmax(d.line_labels[i])] for i in np.flatnonzero(d.ev & (d.y == 1))])
    print(f"  trễ ẩn (dòng xấu đầu -> chuỗi kết thúc): trung vị {np.median(w)/60:.1f} phút, p90 {np.percentile(w,90)/60:.1f} phút, >1 giờ {np.mean(w>3600):.3f}")
