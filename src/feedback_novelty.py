"""
BƯỚC 17 — Học mẫu log mới có người xác nhận: khi một lý do cảnh báo lần đầu xuất hiện, hỏi người vận hành "lành hay xấu?".

Lớp lỗi nhắm tới (thấy ở cả HDFS và BGL): sự kiện chưa có lúc train bị coi là bất thường, kể cả khi đó chỉ là log mới lành tính.

GIAO THỨC CHỐT TRƯỚC KHI CHẠY (25/11/2026)
  - Chuỗi được xử lý theo thời điểm KẾT THÚC; tại đó bộ phát hiện nêu các LÝ DO cảnh báo. Lý do chưa biết -> hỏi 1 lần (tính 1 câu).
    Câu trả lời đến sau `delay`; trong lúc chờ, cảnh báo vẫn báo (tính FP/TP bình thường). Lý do "lành" -> bỏ cảnh báo về sau;
    "xấu" -> luôn báo. Mỗi lý do chỉ hỏi một lần, không xem lại (chủ ý: để lộ rủi ro của danh sách trắng).
  - Phương pháp: luật hiếm (mẫu có trong <= 5 chuỗi train), Markov bậc 2, DeepLog (trung bình xác suất 5 seed, trộn 10% tần suất).
    Markov/DeepLog: vị trí có độ bất ngờ >= ngưỡng là lý do; ngưỡng chọn bằng F1 CÓ phản hồi trên phần tune.
    HDFS thêm luật hạn chờ (dưới 3 lần E5) như lý do riêng, áp dụng cho cả ba phương pháp.
  - Khoá câu hỏi (độ mịn): "mẫu" = từng mẫu log; "bộ mẫu" = tập mẫu có mặt trong chuỗi; "số đếm" = vector đếm (đối chứng: hỏi theo chuỗi).
    Nhãn trả lời: BGL "mẫu" dùng nhãn của chính các dòng mang mẫu đó, "bộ mẫu"/"số đếm" dùng nhãn chuỗi; HDFS chỉ có nhãn chuỗi.
  - Trễ nhãn: 1 giờ, 24 giờ, 7 ngày (HDFS chỉ 1 giờ, 24 giờ vì log dài 38,7 giờ).
  - Chia dữ liệu: BGL như bgl_compare.py (phản hồi bắt đầu từ đầu tune, chấm từ 50%). HDFS: train = 5.582 phiên Normal cũ, chấm phiên
    bắt đầu sau giờ 14,4; phần trước đó là tune + lịch sử phản hồi.
TIÊU CHÍ KẾT LUẬN (trễ 24 giờ, khoá "mẫu" ở BGL và "bộ mẫu" ở HDFS là cấu hình chính)
  (i)  cơ chế có ích: F1 có phản hồi > F1 không phản hồi, KTC 95% bootstrap theo ngày (HDFS: theo giờ) không chứa 0, ở cả hai cách gom của BGL;
  (ii) học sâu có giá trị: F1 DeepLog > max(luật hiếm, Markov), KTC không chứa 0, số câu hỏi không nhiều hơn, ở cả hai cách gom BGL.
       Nếu (ii) sai -> chuyển sang câu hỏi "khi nào học sâu đáng dùng".
  Lưu ý: nhãn BGL gần như quyết định bởi mẫu log, nên (i) có thể đẹp do cấu trúc nhãn. HDFS là phép thử ngược.

SỬA SAU KHI CHẠY (01/12/2026, công khai): lưới ngưỡng chốt ngày 25/11 lấy theo phân vị điểm chuỗi TRAIN. Ở HDFS (train chỉ phủ
  9 phút đầu) ngưỡng tốt của Markov nằm ngoài lưới: F1 không phản hồi 0,073 trong khi ngưỡng tốt nhất chọn trên tune cho 0,907.
  Lớp lỗi chạm mọi phương pháp có điểm liên tục (Markov, DeepLog) ở cả ba bộ, còn luật hiếm có ngưỡng cố định -> thiên vị luật hiếm.
  Sửa: thêm phân vị điểm chuỗi của phần tune (dày ở đuôi) và ngưỡng tốt nhất tính chính xác trên tune. Kết quả lưới cũ vẫn được ghi (cột grid = "train") để đối chiếu.
  Cùng lớp lỗi: eps (tỉ lệ trộn tần suất) khoá 0,1 cho DeepLog, Markov không trộn; bước 15 của HDFS chọn eps trên tune. Ở HDFS, eps
  chọn trên hist là 0,5 và F1 không phản hồi của DeepLog 0,769 -> 0,928. Sửa: Markov và DeepLog cùng phép trộn, eps chọn trên hist
  (F1 không phản hồi) từ feedback.mix_eps trong config.

BỔ SUNG 01/12/2026 — GIỮ CHUỖI ĐANG CHỜ TRẢ LỜI (chốt trước khi chạy nửa sau eval)
  Chẩn đoán chỉ trên tune và NỬA ĐẦU eval (dev): ở BGL global, 1.203/1.224 báo nhầm của luật hiếm có phản hồi (trễ 24 giờ) là chuỗi
  chỉ mang lý do ĐANG CHỜ trả lời: mẫu mới đến thành loạt, mỗi cửa sổ 100 dòng trong lúc chờ lại báo thêm một lần cho cùng nguyên nhân.
  Lớp lỗi thuộc cơ chế cảnh báo (mọi phương pháp, mọi khoá, cả HDFS), không thuộc mô hình. Sửa: simulate(hold=True), xem docstring hàm.
  Đánh đổi: chuỗi bị giữ được báo muộn tới khi có trả lời -> ghi tỉ lệ TP báo muộn và trung vị độ trễ.
  Phần kiểm tra cuối = NỬA SAU eval theo thời gian (F1_test). Tổng F1 cả eval đã từng xem, nhưng chưa chẩn đoán hay chọn gì trên nửa này.
  TIÊU CHÍ (iii), trễ 24 giờ, khoá chính, luật hiếm/Markov/DeepLog đều xét:
    giữ có ích nếu F1 (giữ) > F1 (không giữ) với KTC 95% bootstrap theo ngày trên nửa sau eval không chứa 0 ở BGL global,
    và ở BGL node, HDFS F1 không giảm quá 0,01. Tiêu chí (ii) (DeepLog so với phép đếm) xét lại với giữ, không đổi định nghĩa.
  KẾT QUẢ (chạy một lần sau khi chốt): (iii) đạt. Nửa sau eval, giữ − không giữ: BGL global luật hiếm +0,58 [0,06; 0,79],
    Markov +0,48 [0,03; 0,65], DeepLog +0,54 [0,10; 0,70]; BGL node +0,25 [0,03; 0,56] cả ba; HDFS +0,015 [0,006; 0,024].
    (ii) vẫn không đạt: BGL global DeepLog − luật hiếm −0,084 [−0,106; −0,066]; node +0,002 [0,001; 0,003] nhưng hỏi 169 so với 149.

SỬA 08/12/2026 — RANH GIỚI THỜI GIAN Ở HDFS (phát hiện qua review)
  HDFS chia theo lúc BẮT ĐẦU (hist = phiên bắt đầu trước giờ 14,4) nhưng mô phỏng hỏi/đáp theo lúc KẾT THÚC. Phiên hist cuối
  kết thúc ở giờ 24,81 và lúc chọn ngưỡng, simulate(until = 24,81 giờ) xử lý cả 56.568 phiên eval đã kết thúc trước đó: nhãn
  eval thành câu trả lời trong lúc chọn. Sửa: mốc khoá = lúc phiên train/val cuối kết thúc (14,37 giờ); hist = phiên kết thúc
  trước mốc, ev = phiên bắt đầu từ mốc, phiên vắt ngang mốc không thuộc phần nào; lúc chọn chỉ mô phỏng trên hist
  (select_on_hist). Test bất biến (tests/test_feedback_novelty.py: đảo mọi nhãn ngoài hist -> ngưỡng và cảnh báo trên hist
  không đổi) đạt với bản sửa và bắt được bản cũ. BGL sắp chuỗi theo lúc kết thúc rồi mới cắt nên không dính.
  KẾT QUẢ CHẠY LẠI: HDFS cấu hình chính (trễ 24 giờ, bộ mẫu, giữ) 0,928 cả ba phương pháp như cũ; ngưỡng Markov không đổi;
  nửa sau eval 0,889-0,890 -> 0,890. BGL: luật hiếm và Markov giống hệt; DeepLog lệch <= 0,005 (MPS không tất định).
  Kết luận (i)-(iii) không đổi.

Chạy: python -m src.feedback_novelty --config configs/config_bgl.yaml
"""
import argparse
import heapq
import json

import numpy as np
import pandas as pd

from src.bgl_compare import RARE, lstm_positions, markov_positions, windows_of
from src.bgl_prepare import make_sequences
from src.config import load_config
from src.utils import ensure_dir, get_logger, run_metadata, save_json

logger = get_logger(__name__)
DEADLINE = -1  # lý do "thiếu E5" ở HDFS


class Data:
    """Chuỗi sắp theo thời điểm kết thúc, nhãn, nhãn dòng (nếu có), chỉ số train / tune / eval."""

    def __init__(self, name, seqs, y, end, train, hist, ev, line_labels=None, always=None):
        self.name, self.seqs, self.y, self.end, self.train = name, seqs, y, end, train
        self.hist, self.ev, self.line_labels, self.always = hist, ev, line_labels, always
        self.flat = np.concatenate(seqs)
        self.off = np.r_[0, np.cumsum([len(s) for s in seqs])]


def line_data(name: str, L: dict, kind: str, b: dict) -> Data:
    """Data từ log có nhãn theo dòng (BGL và các log cùng định dạng), chia train / tune / eval theo thứ tự thời gian."""
    raw = make_sequences(L["t"], L["node"], L["key"], L["y"], kind, b)
    # nhãn dòng: lặp lại make_sequences với nhãn làm mã mẫu để lấy nhãn theo đúng thứ tự dòng
    lab = make_sequences(L["t"], L["node"], L["y"], L["y"], kind, b)
    assert [r[3] for r in raw] == [r[3] for r in lab]
    y, end = np.array([r[1] for r in raw]), np.array([r[3] for r in raw], float)
    n = len(raw)
    i1, i2 = int(n * b["train_frac"]), int(n * (b["train_frac"] + b["tune_frac"]))
    nor = np.flatnonzero(y[:i1] == 0)
    tr = nor[np.unique(np.linspace(0, len(nor) - 1, min(b["max_train_sequences"], len(nor))).astype(int))]
    hist, ev = np.zeros(n, bool), np.zeros(n, bool)
    hist[i1:i2], ev[i2:] = True, True
    return Data(f"{name} {kind}", [r[0] for r in raw], y, end, tr, hist, ev, line_labels=[r[0] for r in lab])


def load_bgl(cfg, kind) -> Data:
    return line_data("BGL", dict(np.load(cfg["paths"]["bgl_interim"] / "lines.npz")), kind, cfg["bgl"])


def load_hdfs() -> Data:
    h = load_config("configs/config.yaml")
    sp, ctx = h["paths"]["splits_dir"], pd.read_pickle(h["paths"]["block_context"])[["BlockId", "EventTimes"]]
    parts = [pd.read_pickle(sp / f"{n}.pkl").assign(part=n) for n in ("train", "val", "test")]
    a = pd.concat(parts).merge(ctx, on="BlockId")
    a["end"] = [float(t[-1]) for t in a.EventTimes]
    a["start"] = [float(t[0]) for t in a.EventTimes]
    a = a.sort_values("end", kind="stable").reset_index(drop=True)
    e5 = json.load(open(h["paths"]["event_index"]))[h["hybrid"]["replica_event"]]
    seqs = [np.array(s) for s in a.EventSequence]
    is_tr = a.part.isin(["train", "val"]).to_numpy()
    # mốc khoá (sửa 08/12/2026): lúc phiên train/val cuối kết thúc (giờ 14,37). hist = phiên đã KẾT THÚC trước mốc,
    # ev = phiên BẮT ĐẦU từ mốc; phiên vắt ngang mốc không thuộc phần nào. Trước đây hist = mọi phiên bắt đầu trước giờ
    # 14,4, kéo dài tới giờ 24,81, nên lúc chọn ngưỡng mô phỏng cả 56.568 phiên eval đã kết thúc trước mốc đó.
    lock = float(a.end[is_tr].max())
    ev = (a.start.to_numpy() >= lock) & ~is_tr
    hist = (a.end.to_numpy() <= lock) & ~is_tr
    always = np.array([(s == e5).sum() < 3 for s in seqs])
    return Data("HDFS", seqs, a.Label.to_numpy(), a.end.to_numpy(), np.flatnonzero(is_tr), hist, ev, always=always)


def best_threshold_exact(s: np.ndarray, always: np.ndarray, y: np.ndarray) -> float:
    """Ngưỡng cho F1 tốt nhất khi báo = (s >= ngưỡng) | always, xét MỌI giá trị của s (không lưới). Ngưỡng bằng nhau đi cùng nhau."""
    base_tp, base_fp = int((always & (y == 1)).sum()), int((always & (y == 0)).sum())
    m = ~always
    sv, yv = s[m], y[m]
    o = np.argsort(-sv, kind="stable")
    tp, fp = base_tp + np.cumsum(yv[o]), base_fp + np.cumsum(1 - yv[o])
    last = np.r_[sv[o][1:] != sv[o][:-1], True]
    f = np.where(last, 2 * tp / np.maximum(tp + fp + y.sum(), 1), -1)
    no_alert = 2 * base_tp / max(base_tp + base_fp + y.sum(), 1)
    return float(sv[o][f.argmax()]) if len(sv) and f.max() > no_alert else float(np.inf)


class PositionModels:
    """Xác suất tại từng vị trí của Markov và DeepLog, cùng điểm luật hiếm; chuỗi trùng nhau chỉ tính một lần. Chưa chọn eps."""

    def __init__(self, rare, probs: dict, uni, us_off, ix):
        self.rare, self.probs, self.uni, self.us_off, self.ix = rare, probs, uni, us_off, ix

    def surprise(self, p, eps):
        return -np.log((1 - eps) * p + eps * self.uni + 1e-12)

    def expand(self, f):
        return np.concatenate([f[self.us_off[j] : self.us_off[j + 1]] for j in self.ix])


def position_models(d: Data, cfg) -> PositionModels:
    keys = np.unique(np.concatenate([d.seqs[i] for i in d.train]))
    vocab, unseen = len(keys) + 2, len(keys) + 1
    lut = np.full(int(d.flat.max()) + 2, unseen)
    lut[keys] = np.arange(1, len(keys) + 1)
    uniq, ix = {}, []
    for s in d.seqs:
        ix.append(uniq.setdefault(tuple(lut[s]), len(uniq)))
    us = [np.array(k) for k in uniq]
    tr_u = [ix[i] for i in d.train]
    df = np.zeros(vocab)
    for i in d.train:
        df[np.unique(lut[d.seqs[i]])] += 1
    rare = np.concatenate([(df[us[j]] <= RARE).astype(float) for j in ix])
    wl = [windows_of(s, cfg["model"]["window_size"]) for s in us]
    wins, tr_wins = np.concatenate(wl), np.concatenate([wl[j] for j in tr_u])
    us_off = np.r_[0, np.cumsum([len(s) for s in us])]
    ix = np.array(ix)
    uni = np.bincount(tr_wins[:, -1], minlength=vocab) + 0.1
    uni = (uni / uni.sum())[wins[:, -1]]
    probs = {"Markov 2": np.exp(-np.concatenate(markov_positions(us, tr_u, vocab)))}
    seeds = cfg["robustness"]["seeds"]
    each = [lstm_positions(wins, tr_wins, vocab, cfg, seed, unseen)[0] for seed in seeds]
    probs["DeepLog (5 seed)"] = np.mean(each, 0)
    probs |= {f"DeepLog seed{seed}": p for seed, p in zip(seeds, each)}
    return PositionModels(rare, probs, uni, us_off, ix)


def position_scores(d: Data, cfg) -> tuple[dict, dict]:
    """({phương pháp: điểm tại từng vị trí, nối phẳng}, {phương pháp: eps đã chọn}).
    Markov và DeepLog dùng cùng phép trộn tần suất, eps chọn trên hist như bước 15 của HDFS."""
    pm = position_models(d, cfg)
    out, eps_of = {"luật hiếm": pm.rare}, {}
    always = d.always if d.always is not None else np.zeros(len(d.seqs), bool)

    def mixed(p):
        """Chọn eps (tỉ lệ trộn tần suất) bằng F1 KHÔNG phản hồi tốt nhất trên hist; trả về (eps, độ bất ngờ từng vị trí)."""
        best = None
        for eps in cfg["feedback"]["mix_eps"]:
            sur = pm.surprise(p, eps)
            sm = np.maximum.reduceat(sur, pm.us_off[:-1])[pm.ix]
            t = best_threshold_exact(sm[d.hist], always[d.hist], d.y[d.hist])
            f1 = f1_of(((sm >= t) | always)[d.hist], d.y[d.hist])[0]
            if best is None or f1 > best[0]:
                best = (f1, eps, sur)
        return best[1], pm.expand(best[2])

    for name, p in pm.probs.items():
        eps_of[name], out[name] = mixed(p)
    logger.info("%s: eps chọn trên hist %s", d.name, eps_of)
    return out, eps_of


def seq_max(d: Data, f: np.ndarray) -> np.ndarray:
    return np.maximum.reduceat(f, d.off[:-1])


def simulate(d: Data, f: np.ndarray, th: float, key_kind: str, delay: float, feedback: bool,
             scope: np.ndarray | None = None, hold: bool = False, operator=None) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Trả về (cảnh báo theo chuỗi, số câu hỏi đặt ra ở mỗi chuỗi, độ trễ quyết định theo giây). Chỉ xử lý chuỗi thuộc `scope`
    (mặc định hist hoặc ev), theo thứ tự thời gian. Lúc CHỌN tham số phải gọi với scope = d.hist (select_on_hist): chuỗi ngoài
    scope không đặt câu hỏi nào, nên nhãn của chúng không thể chảy vào quyết định. (Bản cũ lọc theo `until` = lúc kết thúc của
    hist; ở HDFS hist kéo dài tới giờ 24,81 nên 56.568 phiên eval lọt vào lúc chọn — sửa 08/12/2026.)
    `hold` (bổ sung 01/12): chuỗi mà mọi lý do chưa "lành" đều ĐANG CHỜ trả lời thì không báo thêm lần nữa, mà gộp vào cảnh báo đã
    gửi cho lý do đó; khi câu trả lời về, "xấu" -> báo chuỗi đó (muộn, ghi độ trễ), "lành" -> bỏ. Lý do mới hoặc đã biết "xấu" vẫn
    báo ngay. Không dùng thêm nhãn nào: quyết định chỉ chậm lại tới lúc câu trả lời đã có trong mô phỏng cũ.
    `operator` (bước 23): hàm nhận nhãn đúng (True = xấu), trả về (câu trả lời, số lượt hỏi); mặc định trả lời đúng, 1 lượt."""
    n = len(d.seqs)
    smax = seq_max(d, f)
    cand = (smax >= th) | (d.always if d.always is not None else False)
    cand &= (d.hist | d.ev) if scope is None else scope
    alert, asked, late = np.zeros(n, bool), np.zeros(n, int), np.zeros(n)
    status: dict = {}  # khoá -> True nếu lành, False nếu xấu, None nếu đang chờ trả lời
    heap: list = []
    held: dict = {}  # khoá đang chờ -> chuỗi đang giữ vì khoá đó
    wait_on: dict = {}  # chuỗi đang giữ -> các khoá còn chờ
    cnt = 0

    def answer(t, k, benign):
        status[k] = benign
        for j in held.pop(k, []):
            if j not in wait_on:
                continue
            if not benign:
                alert[j], late[j] = True, t - d.end[j]
                del wait_on[j]
            else:
                wait_on[j].discard(k)
                if not wait_on[j]:
                    del wait_on[j]

    order = np.flatnonzero(cand)
    order = order[np.argsort(d.end[order], kind="stable")]
    for i in order:
        while heap and heap[0][0] <= d.end[i]:
            t, _, k, benign = heapq.heappop(heap)
            answer(t, k, benign)
        seq, flagged = d.seqs[i], f[d.off[i] : d.off[i + 1]] >= th
        types = np.unique(seq[flagged])
        if key_kind == "mẫu":
            reasons = [(int(e),) for e in types]
            if d.always is not None and d.always[i]:
                reasons.append((DEADLINE,))
        elif key_kind == "bộ mẫu":
            reasons = [tuple(np.unique(seq).tolist())]
        else:
            reasons = [tuple(sorted((int(e), int(c)) for e, c in zip(*np.unique(seq, return_counts=True))))]
        if not feedback:
            alert[i] = True
            continue
        pending = [k for k in reasons if k in status and status[k] is None]
        if hold and pending and all(k in status and status[k] is not False for k in reasons):
            wait_on[i] = set(pending)
            for k in pending:
                held.setdefault(k, []).append(i)
        else:
            alert[i] = any(status.get(k) is not True for k in reasons)
        for k in reasons:
            if k not in status:
                if key_kind == "mẫu" and d.line_labels is not None and k[0] != DEADLINE:
                    bad = bool(d.line_labels[i][seq == k[0]].any())
                else:
                    bad = bool(d.y[i])
                bad, times = operator(bad) if operator else (bad, 1)
                status[k], asked[i] = None, asked[i] + times
                cnt += 1
                heapq.heappush(heap, (d.end[i] + delay, cnt, k, not bad))
    while heap:  # câu trả lời về sau chuỗi cuối: vẫn quyết các chuỗi đang giữ
        t, _, k, benign = heapq.heappop(heap)
        answer(t, k, benign)
    return alert, asked, late


def select_on_hist(d: Data, f: np.ndarray, ths: list[float], key: str, delay: float, hold: bool) -> float:
    """Ngưỡng cho F1 có phản hồi cao nhất trên hist; mô phỏng CHỈ trên hist (không chuỗi eval nào được hỏi)."""
    return max(ths, key=lambda t: f1_of(simulate(d, f, t, key, delay, True, scope=d.hist, hold=hold)[0][d.hist], d.y[d.hist])[0])


def f1_of(a, y) -> tuple[float, int, int]:
    tp, fp, fn = int((a & (y == 1)).sum()), int((a & (y == 0)).sum()), int((~a & (y == 1)).sum())
    return 2 * tp / max(2 * tp + fp + fn, 1), fp, fn


def thresholds(d: Data, f: np.ndarray, name: str, grid: str = "dense") -> list[float]:
    """Ngưỡng ứng viên của điểm chuỗi (max theo vị trí).
    "train" (lưới chốt ngày 25/11): phân vị điểm chuỗi train. Khi điểm trôi theo thời gian (HDFS: train chỉ phủ 9 phút đầu),
    ngưỡng tốt nằm ngoài lưới này, làm Markov/DeepLog thua oan trong khi luật hiếm có ngưỡng cố định.
    "dense" (mặc định từ 01/12): thêm phân vị điểm chuỗi của phần tune/lịch sử (41 mức đều + 30 mức dày ở đuôi trên, vì bất thường
    chỉ vài phần trăm) và ngưỡng không phản hồi tốt nhất trên tune tính chính xác (không lưới). Chọn vẫn chỉ dùng tune."""
    if name == "luật hiếm":
        return [0.5]
    s = seq_max(d, f)
    tr = s[d.train]
    old = {float(np.percentile(tr, q)) for q in (80, 90, 95, 98, 99, 99.5, 99.9, 100)} | {float(tr.max() + 1), float(tr.max() + 3)}
    if grid == "train":
        return sorted(old)
    h = s[d.hist]
    always = d.always[d.hist] if d.always is not None else np.zeros(len(h), bool)
    levels = np.r_[np.linspace(0, 1, 41), 1 - np.geomspace(1e-4, 0.5, 30)]
    return sorted(old | {float(x) for x in np.quantile(h, levels)} | {best_threshold_exact(h, always, d.y[d.hist])})


def run(d: Data, sc: dict, eps_of: dict, rows: list, delays: list, primary_key: str, grid: str, holds: list) -> dict:
    """Chọn ngưỡng trên phần lịch sử (hist) cho mọi phương pháp × giữ/không × khoá × độ trễ, chấm trên eval
    (cả eval, nửa đầu = dev, nửa sau = test). Trả về {giữ: {phương pháp: (có phản hồi, không phản hồi)}} ở cấu hình chính."""
    saved = {h: {} for h in holds}
    always = d.always if d.always is not None else np.zeros(len(d.seqs), bool)
    dev, test = eval_halves(d)
    for name, f in sc.items():
        ths = thresholds(d, f, name, grid)
        smax = seq_max(d, f)
        single_seed = "seed" in name and "5 seed" not in name
        base = max(ths, key=lambda t: f1_of((smax >= t)[d.hist] | always[d.hist], d.y[d.hist])[0])
        a0 = simulate(d, f, base, "mẫu", 0, False)[0]
        g1, gp, gn = f1_of(a0[d.ev], d.y[d.ev])
        for hold in holds:
            for delay in delays:
                for key in ("mẫu", "bộ mẫu", "số đếm"):
                    if single_seed and (key != primary_key or delay != 86400):
                        continue
                    best = select_on_hist(d, f, ths, key, delay, hold)
                    a, q, late = simulate(d, f, best, key, delay, True, hold=hold)
                    f1, fp, fn = f1_of(a[d.ev], d.y[d.ev])
                    tp = a & (d.y == 1) & d.ev
                    lt = late[tp][late[tp] > 0]
                    rows.append({"grid": grid, "hold": hold, "data": d.name, "method": name, "eps": eps_of.get(name), "key": key, "delay_h": delay / 3600,
                                 "F1": f1, "FP": fp, "FN": fn, "F1_dev": f1_of(a[dev], d.y[dev])[0], "F1_test": f1_of(a[test], d.y[test])[0],
                                 "asked_eval": int(q[d.ev].sum()), "asked_total": int(q.sum()), "TP_late_frac": float(len(lt) / max(tp.sum(), 1)),
                                 "late_median_h": float(np.median(lt) / 3600) if len(lt) else 0.0,
                                 "F1_no_fb": g1, "FP_no_fb": gp, "FN_no_fb": gn, "F1_no_fb_test": f1_of(a0[test], d.y[test])[0], "thr": best})
                    if key == primary_key and delay == 86400:
                        saved[hold][name] = (a, a0)
        logger.info("%s: %s xong", d.name, name)
    return saved


def eval_halves(d: Data) -> tuple[np.ndarray, np.ndarray]:
    """Nửa đầu eval theo thời gian (dev: chẩn đoán, chọn cách sửa) và nửa sau (test: kiểm tra cuối)."""
    ei = np.flatnonzero(d.ev)
    dev, test = np.zeros(len(d.seqs), bool), np.zeros(len(d.seqs), bool)
    dev[ei[: len(ei) // 2]], test[ei[len(ei) // 2 :]] = True, True
    return dev, test


def day_bootstrap(d: Data, pairs: dict, n_boot: int = 1000, mask: np.ndarray | None = None) -> dict:
    """KTC 95% hiệu F1 giữa từng cặp dự đoán; khối lấy mẫu = 1 ngày (BGL) hoặc 1 giờ (HDFS chỉ dài 38,7 giờ). mask: tập con của eval."""
    ei = np.flatnonzero(d.ev if mask is None else mask)
    block = 86400 if d.end.max() - d.end.min() > 7 * 86400 else 3600
    day = (d.end[ei] // block).astype(int)
    days, rng = np.unique(day), np.random.default_rng(0)
    by = {x: ei[day == x] for x in days}
    stats = {}
    for x, idx in by.items():
        stats[x] = {k: [np.array([(p[idx] & (d.y[idx] == 1)).sum(), (p[idx] & (d.y[idx] == 0)).sum(), (~p[idx] & (d.y[idx] == 1)).sum()]) for p in v] for k, v in pairs.items()}
    res = {k: [] for k in pairs}
    f = lambda c: 2 * c[0] / max(2 * c[0] + c[1] + c[2], 1)
    for _ in range(n_boot):
        ds = rng.choice(days, len(days))
        for k in pairs:
            a, b = (sum(stats[x][k][j] for x in ds) for j in (0, 1))
            res[k].append(f(a) - f(b))
    return {k: [float(np.percentile(v, q)) for q in (2.5, 50, 97.5)] for k, v in res.items()}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="configs/config_bgl.yaml")
    ap.add_argument("--grids", default="dense,train", help="lưới ngưỡng: dense (mặc định), train (lưới chốt 25/11, để đối chiếu)")
    args = ap.parse_args()
    cfg = load_config(args.config)
    out = ensure_dir(cfg["paths"]["results_dir"])
    rows, summary = [], {}
    for d, delays, pk in [(load_bgl(cfg, "global"), [3600, 86400, 604800], "mẫu"), (load_bgl(cfg, "node"), [3600, 86400, 604800], "mẫu"),
                          (load_hdfs(), [3600, 86400], "bộ mẫu")]:
        sc, eps_of = position_scores(d, cfg)
        logger.info("%s: chấm điểm xong, eval %d chuỗi, bất thường %.3f", d.name, d.ev.sum(), d.y[d.ev].mean())
        holds = cfg["feedback"]["hold_pending"]
        for grid in args.grids.split(","):
            saved = run(d, sc, eps_of, rows, delays, pk, grid, holds)
            ci = {}
            for h, s in saved.items():
                tag = " [giữ]" if h else ""
                pairs = {f"phản hồi − không ({m}){tag}": s[m] for m in ("luật hiếm", "Markov 2", "DeepLog (5 seed)")}
                pairs |= {f"DeepLog − {m} (có phản hồi){tag}": (s["DeepLog (5 seed)"][0], s[m][0]) for m in ("luật hiếm", "Markov 2")}
                if not h:
                    pairs |= {f"DeepLog − {m} (không phản hồi)": (s["DeepLog (5 seed)"][1], s[m][1]) for m in ("luật hiếm", "Markov 2")}
                ci |= pairs
            if len(saved) > 1:
                ci |= {f"giữ − không giữ ({m})": (saved[True][m][0], saved[False][m][0]) for m in ("luật hiếm", "Markov 2", "DeepLog (5 seed)")}
            _, test = eval_halves(d)
            summary.setdefault(grid, {})[d.name] = {"n_eval": int(d.ev.sum()), "ci": day_bootstrap(d, ci),
                                                    "ci_test": day_bootstrap(d, {k: v for k, v in ci.items() if k.startswith("giữ")}, mask=test)}
            pd.DataFrame(rows).to_csv(out / "feedback_novelty.csv", index=False)
            save_json({"meta": run_metadata(cfg), "summary": summary}, out / "feedback_novelty.json")
    logger.info("Xong")


if __name__ == "__main__":
    main()
