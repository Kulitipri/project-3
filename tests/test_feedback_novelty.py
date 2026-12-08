import itertools
import unittest

import numpy as np

from src.feedback_novelty import Data, best_threshold_exact, f1_of, select_on_hist, simulate

DAY = 86400.0


def toy(seqs, y, end, line_labels=None, hist=None):
    """Bộ dữ liệu nhỏ: mọi chuỗi thuộc eval trừ khi chỉ rõ hist; train rỗng (không dùng trong simulate)."""
    n = len(seqs)
    hist = np.zeros(n, bool) if hist is None else np.asarray(hist)
    return Data("toy", [np.array(s) for s in seqs], np.array(y), np.array(end, float), np.array([], int), hist, ~hist,
                line_labels=None if line_labels is None else [np.array(lb) for lb in line_labels])


def score_new(d, new):
    """Điểm 1 ở vị trí mang mẫu thuộc `new` (mẫu "mới"), 0 ở chỗ khác."""
    return np.concatenate([np.isin(s, list(new)).astype(float) for s in d.seqs])


class BestThresholdExact(unittest.TestCase):
    def test_matches_brute_force(self):
        rng = np.random.default_rng(0)
        for _ in range(200):
            n = int(rng.integers(1, 30))
            s, y = rng.integers(0, 6, n).astype(float), rng.integers(0, 2, n)
            always = rng.random(n) < 0.15
            th = best_threshold_exact(s, always, y)
            got = f1_of((s >= th) | always, y)[0]
            best = max(f1_of((s >= t) | always, y)[0] for t in list(s) + [np.inf])
            self.assertAlmostEqual(got, best)


class Simulate(unittest.TestCase):
    def setUp(self):
        # mẫu 9 mới, lành; xuất hiện thành loạt trong 1 giờ đầu. Mẫu 8 mới, xấu, ở ngày 2.
        seqs = [[1, 9], [9, 1], [9], [1, 9], [1], [8, 1], [8], [9, 1]]
        y = [0, 0, 0, 0, 0, 1, 1, 0]
        end = [0, 600, 1200, 1800, 2400, DAY + 10, DAY + 20, 3 * DAY]
        lines = [[0] * len(s) for s in seqs]
        lines[5], lines[6] = [1, 0], [1]
        self.d = toy(seqs, y, end, line_labels=lines)
        self.f = score_new(self.d, {8, 9})

    def test_no_hold_alerts_every_pending_window(self):
        a, q, late = simulate(self.d, self.f, 0.5, "mẫu", 3600, True)
        self.assertEqual(a.tolist(), [1, 1, 1, 1, 0, 1, 1, 0])
        self.assertEqual(int(q.sum()), 2)
        self.assertFalse(late.any())

    def test_hold_groups_pending_windows_without_extra_questions(self):
        a, q, late = simulate(self.d, self.f, 0.5, "mẫu", 3600, True, hold=True)
        # cửa sổ đầu của mẫu 9 vẫn báo (câu hỏi = cảnh báo); các cửa sổ sau trong lúc chờ bị giữ, câu trả lời "lành" -> bỏ.
        # cửa sổ thứ 2 của mẫu 8 (xấu) bị giữ, được báo khi câu trả lời về: trễ = (DAY + 10 + 3600) - (DAY + 20)
        self.assertEqual(a.tolist(), [1, 0, 0, 0, 0, 1, 1, 0])
        self.assertEqual(int(q.sum()), 2)
        self.assertEqual(late.tolist(), [0, 0, 0, 0, 0, 0, 3590, 0])

    def test_hold_reports_late_alert_when_answer_is_bad(self):
        d = toy([[8], [8], [1]], [1, 1, 0], [0, 100, 10 * DAY], line_labels=[[1], [1], [0]])
        a, q, late = simulate(d, score_new(d, {8}), 0.5, "mẫu", DAY, True, hold=True)
        self.assertEqual(a.tolist(), [1, 1, 0])
        self.assertEqual(int(q.sum()), 1)
        self.assertEqual(late.tolist(), [0, DAY - 100, 0])

    def test_hold_never_holds_new_or_known_bad_reasons(self):
        d = toy([[8], [8, 7], [8]], [1, 1, 1], [0, 10, 2 * DAY], line_labels=[[1], [1, 1], [1]])
        a, q, late = simulate(d, score_new(d, {7, 8}), 0.5, "mẫu", DAY, True, hold=True)
        self.assertEqual(a.tolist(), [1, 1, 1])  # chuỗi 2 có mẫu 7 mới -> báo ngay; chuỗi 3: 8 đã biết xấu -> báo ngay
        self.assertFalse(late.any())
        self.assertEqual(int(q.sum()), 2)

    def test_scope_does_not_change_earlier_decisions(self):
        for hold, key, delay in itertools.product((False, True), ("mẫu", "bộ mẫu", "số đếm"), (0, 3600, DAY)):
            full = simulate(self.d, self.f, 0.5, key, delay, True, hold=hold)[0]
            early = self.d.end <= 2400
            cut = simulate(self.d, self.f, 0.5, key, delay, True, scope=early, hold=hold)[0]
            self.assertEqual(full[early].tolist(), cut[early].tolist(), (hold, key, delay))


class NoFutureLabels(unittest.TestCase):
    """Phép kiểm tra bất biến (08/12/2026): đảo MỌI nhãn ngoài hist thì ngưỡng chọn và cảnh báo trên hist không đổi.
    Dữ liệu cố ý cho chuỗi eval kết thúc xen giữa các chuỗi hist (như HDFS: phiên dài, chia theo lúc bắt đầu)."""

    def test_selection_ignores_labels_outside_hist(self):
        rng = np.random.default_rng(1)
        for trial in range(40):
            n = 40
            seqs = [rng.integers(0, 6, int(rng.integers(1, 4))) for _ in range(n)]
            end = np.sort(rng.uniform(0, 3 * DAY, n))
            hist = rng.random(n) < 0.5
            y = rng.integers(0, 2, n)
            lines = [rng.integers(0, 2, len(s)) for s in seqs]
            d = Data("toy", seqs, y, end, np.array([], int), hist, ~hist, line_labels=lines)
            flipped = Data("toy", seqs, np.where(hist, y, 1 - y), end, np.array([], int), hist, ~hist,
                           line_labels=[lb if h else 1 - lb for lb, h in zip(lines, hist)])
            f = rng.random(sum(len(s) for s in seqs))
            ths = sorted(set(np.round(f, 1)))
            for key, delay, hold in itertools.product(("mẫu", "bộ mẫu", "số đếm"), (0, 3600, DAY), (False, True)):
                t1, t2 = (select_on_hist(x, f, ths, key, delay, hold) for x in (d, flipped))
                self.assertEqual(t1, t2, (trial, key, delay, hold))
                a1 = simulate(d, f, t1, key, delay, True, scope=hist, hold=hold)[0]
                a2 = simulate(flipped, f, t1, key, delay, True, scope=hist, hold=hold)[0]
                self.assertEqual(a1[hist].tolist(), a2[hist].tolist(), (trial, key, delay, hold))

if __name__ == "__main__":
    unittest.main()
