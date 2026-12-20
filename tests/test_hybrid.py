import unittest

import numpy as np
import pandas as pd

from src.adaptive_questions import AdaptiveQuestions, People
from src.feedback_novelty import PositionModels
from src.hybrid_compare import mean_diff
from src.hybrid_questions import OFF, better, choose, combined, hybrid_scores
from tests.test_feedback_novelty import toy

H = 3600.0


class HybridTests(unittest.TestCase):
    def run_alerts(self, d, f, th):
        return AdaptiveQuestions(d, f, th, H, People()).run()[0]

    def test_benign_neighbour_no_longer_hides_unseen_template(self):
        # 5 = dòng lành đứng cạnh, mô hình chấm cao; 9 = mẫu lỗi chưa từng thấy, mô hình chấm thấp
        n = 6
        d = toy([[5, 9]] * n, [1] * n, np.arange(n) * 2 * H, line_labels=[[0, 1]] * n)
        score, rare = np.tile([10.0, 1.0], n), np.tile([0.0, 1.0], n)
        self.assertFalse(self.run_alerts(d, score, 5)[1:].any())
        self.assertTrue(self.run_alerts(d, combined(rare, score), 5).all())

    def data(self, seed, n=120):
        """Mẫu 1 đã quen nhưng xấu khi đứng sau mẫu 2; mẫu 9 hiếm và lành."""
        rng = np.random.default_rng(seed)
        seqs = [[3, 1], [2, 1], [3, 9]]
        pick = rng.choice(3, n, p=[0.6, 0.3, 0.1])
        labels = [[0, int(k == 1)] for k in pick]
        d = toy([seqs[k] for k in pick], [int(k == 1) for k in pick], np.arange(n) * H / 2, line_labels=labels, hist=np.arange(n) < n // 2)
        d.train = np.flatnonzero(d.y == 0)[:5]
        rare = np.concatenate([[0, float(k == 2)] for k in pick])
        prob = np.concatenate([[0.9, 0.01 if k == 1 else 0.9] for k in pick])
        return d, PositionModels(rare, {"m": prob}, np.full(len(prob), 0.5), d.off, np.arange(n))

    def test_model_is_used_only_when_tune_supports_it(self):
        d, pm = self.data(0)
        c = choose(d, pm, "m", [0], H, None, 2, 10)
        self.assertEqual(c["eps"], 0)
        self.assertEqual(c["errors"], c["off"]["errors"] - int(d.y[d.hist].sum()))
        self.assertTrue(self.run_alerts(d, hybrid_scores(pm, "m", c), c["threshold"])[d.y == 1].all())

    def test_model_stays_off_when_rare_rule_is_enough(self):
        d, pm = self.data(0)
        for i, seq in enumerate(d.seqs):  # nay chỉ mẫu hiếm 9 là lỗi
            d.line_labels[i] = (seq == 9).astype(int)
            d.y[i] = int((seq == 9).any())
        c = choose(d, pm, "m", [0, 0.5], H, None, 2, 10)
        self.assertEqual((c["eps"], c["threshold"]), (None, OFF))
        np.testing.assert_equal(self.run_alerts(d, hybrid_scores(pm, "m", c), c["threshold"]), self.run_alerts(d, pm.rare, 0.5))

    def test_sign_test_needs_more_than_luck(self):
        old = np.array([True] * 10 + [False] * 10)
        fix = lambda fixed, broken: np.array([False] * fixed + [True] * (10 - fixed) + [True] * broken + [False] * (10 - broken))
        self.assertEqual([better(fix(*x), old) for x in ((1, 0), (2, 0), (3, 0), (5, 3), (9, 2))], [False, False, True, False, True])

    def test_eval_labels_cannot_change_choice(self):
        for seed in range(5):
            d, pm = self.data(seed)
            before = choose(d, pm, "m", [0, 0.5], H, None, 2, 10)
            for i in np.flatnonzero(d.ev):
                d.y[i] = 1 - d.y[i]
                d.line_labels[i] = 1 - d.line_labels[i]
            self.assertEqual(before, choose(d, pm, "m", [0, 0.5], H, None, 2, 10))

    def test_mean_diff_resamples_blocks(self):
        t = pd.DataFrame([dict(block=b, kind=k, method=m, ask=True, F1=v) for b in "abc" for k in ("global", "node")
                          for m, v in (("x", 0.9), ("y", 0.8))])
        r = mean_diff(t, ("x", True), ("y", True))
        self.assertAlmostEqual(r["mean"], 0.1)
        self.assertEqual((r["up"], r["down"], r["cells"], r["blocks"]), (6, 0, 6, 3))
        self.assertAlmostEqual(r["ci"][0], 0.1)


if __name__ == "__main__":
    unittest.main()
