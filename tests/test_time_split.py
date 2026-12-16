import unittest

import numpy as np
import pandas as pd

from src.walk_forward import split_fold, windows

from src.time_split import split_masks, subset_hours

H = 3600.0


class SplitMasks(unittest.TestCase):
    def setUp(self):
        rng = np.random.default_rng(0)
        self.t0 = np.sort(rng.uniform(0, 40 * H, 2000))
        self.t_end = self.t0 + rng.exponential(3 * H, 2000)  # phiên dài: tune kết thúc lâu sau khi eval cũ bắt đầu

    def test_earliest_eval_starts_after_everything_used_has_ended(self):
        for learn_end in (None, 0.0, 20 * H):
            tune, ev, lock = split_masks(self.t0, self.t_end, 200, "earliest", 0, learn_end)
            self.assertTrue(tune[:200].all() and not tune[200:].any())
            self.assertLessEqual(self.t_end[tune].max(), lock)
            if learn_end is not None:
                self.assertLessEqual(learn_end, lock)
            self.assertTrue((self.t0[ev] >= lock).all())
            self.assertFalse((tune & ev).any())
            # phiên không thuộc tune mà bắt đầu trước mốc: không được chấm
            self.assertFalse(ev[~tune & (self.t0 < lock)].any())
            self.assertTrue(ev[~tune & (self.t0 >= lock)].all())

    def test_masks_do_not_depend_on_labels(self):
        a = split_masks(self.t0, self.t_end, 200, "earliest", 0, 5 * H)
        b = split_masks(self.t0, self.t_end, 200, "earliest", 0, 5 * H)
        self.assertTrue((a[0] == b[0]).all() and (a[1] == b[1]).all())

    def test_random_mode_is_unchanged_reference(self):
        tune, ev, lock = split_masks(self.t0, self.t_end, 200, "random", 42, None)
        self.assertIsNone(lock)
        self.assertEqual(int(tune.sum()), 200)
        self.assertTrue((ev == ~tune).all())


class SubsetHours(unittest.TestCase):
    def test_contiguous_block_uses_real_window(self):
        # lưu lượng đổi: 1.000 phiên trong 1 giờ đầu, 1.000 phiên trong 9 giờ sau
        t0 = np.r_[np.linspace(0, H, 1000), np.linspace(H + 1, 10 * H, 1000)]
        first = np.arange(2000) < 1000
        self.assertAlmostEqual(subset_hours(t0, first), 1.0, places=3)
        self.assertAlmostEqual(subset_hours(t0, ~first), 9.0, places=2)
        # cách cũ (tổng giờ × tỉ lệ phiên) cho 5 giờ cho cả hai phần

    def test_random_sample_is_fraction_of_window(self):
        rng = np.random.default_rng(0)
        t0 = np.sort(rng.uniform(0, 10 * H, 10000))
        sample = np.zeros(10000, bool)
        sample[rng.choice(10000, 1000, replace=False)] = True
        self.assertAlmostEqual(subset_hours(t0, sample), 1.0, delta=0.01)


class WalkForwardTests(unittest.TestCase):
    def setUp(self):
        self.cfg = {"seed": 3, "split": {"val_ratio": .25},
                    "week8": {"walk_forward": {"normal_budget": 4, "test_start_hours": [7, 9], "tune_hours": 2}}}
        # Phiên bắt đầu ở 6 và kết thúc đúng 7 chưa đủ điều kiện khi khoá.
        self.df = pd.DataFrame({"begin": np.array([0, 1, 2, 3, 4, 5, 5, 6, 7, 7, 8, 9, 10])*H,
                                "end": np.array([1, 2, 3, 4, 5, 6, 6, 7, 8, 8, 11, 10, 11])*H,
                                "Label": [0, 0, 0, 0, 0, 0, 1, 0, 0, 1, 0, 0, 1]})

    def test_crossing_sessions_and_nonoverlapping_tests(self):
        checked = []
        for _, left, start, stop in windows(self.cfg, 11*H):
            train, val, tune, test, _ = split_fold(self.df, self.cfg, left, start, stop)
            self.assertTrue((pd.concat([train, val]).end < left).all())
            self.assertTrue((tune.begin >= left).all() and (tune.end < start).all())
            self.assertEqual(len(train), 3)
            checked.extend(test.index)
        self.assertEqual(checked, [8, 9, 10, 11, 12])

    def test_future_and_crossing_labels_cannot_change_learning_or_tune(self):
        _, left, start, stop = next(windows(self.cfg, 11*H))
        changed = self.df.copy()
        future = changed.end >= start
        changed.loc[future, "Label"] = 1 - changed.loc[future, "Label"]
        before, after = [split_fold(frame, self.cfg, left, start, stop) for frame in (self.df, changed)]
        for a, b in zip(before[:3], after[:3]):
            pd.testing.assert_frame_equal(a, b)
        self.assertEqual(before[2].index.tolist(), [5, 6])

    def test_empty_class_does_not_fall_back_to_future_data(self):
        self.df.loc[6, "Label"] = 0
        with self.assertRaises(ValueError):
            split_fold(self.df, self.cfg, 5*H, 7*H, 9*H)


if __name__ == "__main__":
    unittest.main()
