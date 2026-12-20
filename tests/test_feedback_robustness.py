import unittest

import numpy as np

from src.feedback_novelty import simulate
from src.feedback_robustness import DAY, Operator, distinct, part, rolling_fold, rolling_split
from tests.test_feedback_novelty import score_new, toy


class OperatorTests(unittest.TestCase):
    def rate(self, p, confirm, shared=0.0, n=40000):
        op = Operator(p, confirm, shared, np.random.default_rng(0))
        res = [op(bool(i % 2)) for i in range(n)]
        return np.mean([a != bool(i % 2) for i, (a, _) in enumerate(res)]), np.mean([q for _, q in res])

    def test_error_rate_and_cost_match_formula(self):
        for p in (0.0, 0.1, 0.3):
            wrong, cost = self.rate(p, False)
            self.assertAlmostEqual(wrong, p, delta=0.01)
            self.assertEqual(cost, 1)
            wrong, cost = self.rate(p, True)
            self.assertAlmostEqual(wrong, 3 * p**2 - 2 * p**3, delta=0.01)
            self.assertAlmostEqual(cost, 2 + 2 * p * (1 - p), delta=0.02)

    def test_fully_shared_errors_gain_nothing(self):
        wrong, cost = self.rate(0.2, True, shared=1.0)
        self.assertAlmostEqual(wrong, 0.2, delta=0.01)
        self.assertEqual(cost, 2)

    def test_wrong_answer_silences_bad_template_and_perfect_one_changes_nothing(self):
        d = toy([[9], [9], [9]], [1, 1, 1], [0, 2 * DAY, 4 * DAY], line_labels=[[1], [1], [1]])
        f = score_new(d, {9})
        run = lambda op: simulate(d, f, 0.5, "mẫu", DAY, True, hold=True, operator=op)
        self.assertEqual(run(lambda bad: (not bad, 1))[0].tolist(), [True, False, False])
        alert, asked, _ = run(lambda bad: (bad, 2))
        np.testing.assert_equal(alert, run(None)[0])
        self.assertEqual(asked.tolist(), [2, 0, 0])


class RollingTests(unittest.TestCase):
    def data(self, seed=0, n=200):
        rng = np.random.default_rng(seed)
        seqs = [rng.integers(0, 12, 4) for _ in range(n)]
        labels = [(s >= 10).astype(int) for s in seqs]
        return toy(seqs, [int(x.any()) for x in labels], np.arange(n) * DAY / 5, line_labels=labels)

    def test_split_is_ordered_and_train_is_normal(self):
        d = self.data()
        for cut in (0.2, 0.5, 0.9):
            rolling_split(d, cut, 0.1, 50)
            h, e = np.flatnonzero(d.hist), np.flatnonzero(d.ev)
            self.assertTrue(d.train.max() < h.min() and h.max() < e.min())
            self.assertEqual((len(h), len(e)), (20, 20))
            self.assertFalse(d.y[d.train].any())

    def test_part_gives_same_decisions_as_full_stream(self):
        d = self.data(1)
        rolling_split(d, 0.5, 0.1, 50)
        f = np.random.default_rng(2).random(len(d.flat))
        keep = d.hist | d.ev
        sub, g = part(d, f, keep)
        for hold in (False, True):
            full, small = (simulate(x, s, 0.6, "mẫu", DAY, True, hold=hold) for x, s in ((d, f), (sub, g)))
            for a, b in zip(full, small):
                np.testing.assert_equal(a[keep], b)

    def test_distinct_groups_thresholds_with_equal_flags(self):
        f = np.array([1.0, 2.0, 2.0, 5.0])
        self.assertEqual(sorted(distinct(f, [1.5, 2.0, 3.0, 4.0, 9.0]).values()), [[1.5, 2.0], [3.0, 4.0], [9.0]])

    def test_eval_labels_cannot_change_selection(self):
        ths = [0.2, 0.5, 0.7, 0.9, 0.97]
        for seed in range(5):
            d = self.data(seed)
            rolling_split(d, 0.6, 0.1, 50)
            f = np.random.default_rng(seed).random(len(d.flat))
            before = [(r["F1_tune"], r["configs"]) for r in rolling_fold(d, [(f, ths)])]
            for i in np.flatnonzero(~d.hist):
                d.line_labels[i] = 1 - d.line_labels[i]
                d.y[i] = 1 - d.y[i]
            self.assertEqual(before, [(r["F1_tune"], r["configs"]) for r in rolling_fold(d, [(f, ths)])])


if __name__ == "__main__":
    unittest.main()
