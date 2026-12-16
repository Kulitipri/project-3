import types
import unittest
from collections import Counter

import numpy as np
import torch

from src.adaptive_threshold import AdaptiveThreshold
from src.stream_compare import Stream, compute_f1, feedback, pair_triggers
from src.stream_grouping import grouped
from src.walk_ablation import hot_pairs, maxima, per_fold, response_times, threshold_interval, tied


def bare(seqs, times, train, window=3, tune=None):
    """Stream không đọc file: chỉ các thuộc tính mà hàm cần."""
    s = Stream.__new__(Stream)
    s.window, s.seqs, s.times, s.n, s.train = window, seqs, times, len(seqs), train
    s.y = np.array([0] * len(seqs))
    s.t0 = np.array([t[0] for t in times], float)
    s.t_end = np.array([t[-1] for t in times], float)
    s.stream_end = float(s.t_end.max())
    s.is_tune = np.zeros(len(seqs), bool) if tune is None else tune
    s.session_freq = Counter(e for q in train for e in set(q))
    counts = np.zeros(31)
    for q in train:
        np.add.at(counts, q, 1)
    s.unigram = (counts + 0.1) / (counts.sum() + 3.1)
    ids, block, stamp, pair, pos = {}, [], [], [], []
    for b, (q, t) in enumerate(zip(seqs, times)):
        for i in range(window, len(q)):
            block.append(b), stamp.append(t[i]), pos.append(i)
            pair.append(ids.setdefault(tuple(q[i - window:i + 1]), len(ids)))
    s.block, s.stamp, s.pair, s.pos = map(np.array, (block, stamp, pair, pos))
    s.pairs = torch.tensor(list(ids))
    s.first_row = np.full(s.n, -1)
    s.first_row[s.block[::-1]] = np.arange(len(block))[::-1]
    return s


class RareAndSurprisalTests(unittest.TestCase):
    def test_rare_times_uses_training_session_frequency_only(self):
        s = bare([[1, 2, 3, 9], [1, 2, 4], [1, 2, 3]], [np.array([0, 1, 2, 3]), np.array([5, 6, 7]), np.array([8, 9, 10])],
                 [[1, 2, 3]] * 5 + [[1, 2, 3, 4]])
        self.assertEqual(s.rare_times(0).tolist(), [3.0, np.inf, np.inf])
        self.assertEqual(s.rare_times(1).tolist(), [3.0, 7.0, np.inf])
        self.assertEqual(s.rare_times(1, low=1).tolist(), [np.inf, 7.0, np.inf])

    def test_mixing_lowers_surprise_of_frequent_events_more_than_rare_ones(self):
        s = bare([[1, 1, 1, 2], [1, 1, 1, 3]], [np.arange(4), np.arange(4)], [[1, 2, 2, 2, 2, 2]] * 10 + [[3]])
        p = np.array([1e-6, 1e-6])
        pure, mixed = s.surprisal(p, 0.0), s.surprisal(p, 0.2)
        self.assertAlmostEqual(pure[0], pure[1])
        self.assertLess(mixed[0], mixed[1])
        self.assertTrue((mixed < pure).all())

    def test_first_crossing_is_the_earliest_hot_event(self):
        s = bare([[1, 1, 1, 2, 3, 2]], [np.array([0, 1, 2, 3, 4, 5])], [[1]])
        hot = np.array([int(p[-1]) == 2 for p in s.pairs])
        self.assertEqual(s.first_crossing(hot).tolist(), [3.0])
        self.assertEqual(pair_triggers(s, hot), {0: [3, 5]})

    def test_markov_is_a_probability_and_prefers_seen_transitions(self):
        s = bare([[1, 2, 3, 1], [1, 2, 3, 5]], [np.arange(4), np.arange(4)], [[1, 2, 3, 1, 2, 3, 1]] * 20)
        p = s.markov(2)
        self.assertTrue(((p > 0) & (p < 1)).all())
        self.assertGreater(p[0], p[1])


class FeedbackTests(unittest.TestCase):
    def run_feedback(self, kind, labels, delay=1.0, flip=0.0, radius=0.1):
        n = len(labels)
        seqs = [[1, 2, 3, 6]] * n
        times = [np.array([100 * i, 100 * i + 1, 100 * i + 2, 100 * i + 3]) for i in range(n)]
        s = bare(seqs, times, [[1, 2, 3]] * 5)
        s.y = np.array(labels)
        hidden = np.ones((len(s.pairs), 4))
        inf = np.full(n, np.inf)
        return feedback(s, {b: [3] for b in range(n)}, inf, inf, hidden, kind, radius, 0, 0, delay, flip, 0)

    def test_every_kind_suppresses_repeats_after_a_normal_verdict(self):
        for kind in ("exact", "count", "lstm"):
            alert, asked = self.run_feedback(kind, [0, 0, 0, 0])
            self.assertEqual(asked, 1)
            self.assertTrue(np.isfinite(alert[0]))
            self.assertTrue(np.isinf(alert[1:]).all())

    def test_confirmed_anomalies_are_never_suppressed(self):
        for kind in ("exact", "count"):
            alert, asked = self.run_feedback(kind, [1, 1, 1])
            self.assertEqual(asked, 3)

    def test_late_labels_suppress_nothing(self):
        alert, asked = self.run_feedback("exact", [0, 0, 0], delay=10_000.0)
        self.assertEqual(asked, 3)

    def test_compute_f1(self):
        y = np.array([1, 0, 1, 0])
        self.assertAlmostEqual(compute_f1(np.array([1.0, np.inf, np.inf, 2.0]), y, np.ones(4, bool)), 0.5)


class InjectionTests(unittest.TestCase):
    def test_threshold_respects_ties(self):
        from src.sequence_injection import cutoff
        scores = np.array([2., 2., 8., 8., 9.])
        self.assertEqual((scores > cutoff(scores, 1, 2)).sum(), 1)

    def test_rank_charges_all_tied_normal_sessions(self):
        from src.sequence_injection import normal_rank
        ranks = normal_rank(np.array([4., 3., 1.]), np.array([1., 3., 3.]))
        self.assertEqual(ranks.tolist(), [0, 2, 3])

    def test_paired_interval_uses_named_model(self):
        import pandas as pd
        from src.sequence_injection import interval
        hits = pd.DataFrame({"deeplog": [True, True], "other": [False, False]})
        self.assertEqual(list(interval(hits, np.array([2, 1]), 10, np.random.default_rng(1))), [1., 1.])

    def test_distant_swap_preserves_markov_support(self):
        from src.sequence_injection import triples, variants
        q = (2, 3, 1, 1, 1, 2, 1, 1, 1, 1, 1, 1, 2, 1, 1)
        alt = dict(variants(q, 5, {q}, [3], np.random.default_rng(7)))
        self.assertEqual(set(alt), {"delete", "repeat", "swap", "rare", "distant"})
        for kind, t in alt.items():
            self.assertEqual(t[:5], q[:5])
            self.assertNotEqual(t, q)
            if kind in ("distant", "swap"):
                self.assertEqual(sorted(t), sorted(q))
        self.assertEqual(triples(q, 5), triples(alt["distant"], 5))


class AdaptiveTests(unittest.TestCase):
    def setUp(self):
        self.cfg = {
            "seed": 7,
            "streaming": {"surprisal_grid": [3, 4, 5, 6, 7], "feedback_k": 0, "feedback_wait": 5},
            "week8": {"group_timeout_sec": 8, "adaptive": {
                "period_sec": 10, "history_sec": 15, "min_patterns_per_class": 2}},
        }

    def test_duplicates_boundary_and_expiration(self):
        p = AdaptiveThreshold(self.cfg, 3, lock=5)
        for _ in range(30):
            p.observe(7, "a", 7.5, 0)
        p.observe(8, "x", 6, 1)
        p.observe(9, "y", 9, 1)
        p.observe(10, "b", 6.5, 0)
        self.assertTrue(p.accepts(10, 4))
        self.assertFalse(p.accepts(20, 5))
        self.assertTrue(p.accepts(20, 6))
        self.assertTrue(p.accepts(30, 4))
        self.assertEqual([e["threshold"] for e in p.log], [3, 5, 3])

    def test_conflicting_pattern_never_counts_as_normal(self):
        p = AdaptiveThreshold(self.cfg, 3, lock=11)
        for key, label in [("a", 0), ("b", 0), ("b", 1), ("c", 1)]:
            p.observe(8, key, 7.5, label)
        self.assertTrue(p.accepts(12, 4))
        self.assertFalse(p.log)
        self.assertTrue(p.accepts(21, 4))
        self.assertEqual(p.log[0]["normal"], 1)

    def test_unreturned_feedback_cannot_change_earlier_decisions(self):
        self.cfg["week8"]["adaptive"]["history_sec"] = 25
        # Block 4 được hỏi trước giây 10, nhưng sự kiện cuối đến ở giây 15.
        seqs = [[1, i] for i in range(2, 6)] + [[1, 6, 9], [1, 7], [1, 8]]
        times = [np.array([0, i]) for i in range(1, 5)] + [
            np.array([0, 5, 15]), np.array([10, 11]), np.array([19, 21])]
        s = bare(seqs, times, [[1, 2]], window=1)
        triggers = {b: [1] for b in range(len(seqs))}
        scores = np.array([6, 6, 8, 8, 4, 5, 5, 5])
        empty = np.full(s.n, np.inf)
        def simulate(label):
            s.y = np.array([0, 0, 1, 1, label, 0, 0])
            p = AdaptiveThreshold(self.cfg, 3, lock=0)
            alerts, _ = grouped(s, triggers, empty, empty, 1, 0, self.cfg, probe=True, hold=False,
                                adaptive=p, pair_scores=scores)
            return p.log, alerts
        left, a = simulate(0)
        right, b = simulate(1)
        self.assertEqual(left[0], right[0])
        np.testing.assert_equal(a[:6], b[:6])
        self.assertTrue(np.isinf(a[5]))
        self.assertTrue(np.isinf(b[5]))
        self.assertTrue(np.isinf(a[6]))
        self.assertEqual(b[6], 21)


class AblationTests(unittest.TestCase):
    def test_wait_feedback_and_ask_only_use_same_causal_prefix(self):
        starts = [0, 1, 2, 9, 10]
        seqs = [[1, 2, 3, 4, 1] for _ in starts]
        s = bare(seqs, [np.arange(5) + t for t in starts], seqs)
        s.cfg = {"seed": 17, "week8": {"group_timeout_sec": 15},
                 "streaming": {"label_delays_sec": [4], "feedback_k": 1, "feedback_wait": 5}}
        empty = np.full(s.n, np.inf)
        unseen = empty.copy()
        unseen[-1] = 12
        results = list(response_times(s, {b: [3] for b in range(s.n)}, unseen, empty))
        self.assertEqual(results[0][1].tolist(), [4, 5, 6, 13, 12])
        self.assertEqual(results[1][1].tolist(), [4, 5, 6, np.inf, 12])
        np.testing.assert_equal(results[1][1], results[2][1])
        self.assertEqual([asked for _, _, asked in results], [0, 3, 2])

    def test_ties_do_not_depend_on_grid_order(self):
        grid = [("a", .5), ("b", .9), ("c", .9), ("d", .1)]
        self.assertEqual(tied(grid)["configs"], ["b", "c"])
        self.assertEqual(set(tied(grid[::-1])["configs"]), {"b", "c"})
        self.assertEqual(tied(grid)["tried"], 4)

    def test_threshold_interval_keeps_tune_predictions(self):
        y, scores = np.array([0, 0, 1, 1]), np.array([1., 2., 6., 9.])
        thresholds, value = threshold_interval(y, scores)
        self.assertEqual(value, 1)
        self.assertEqual(len(thresholds), 3)
        self.assertTrue(thresholds[0] > 2 and thresholds[-1] == 6)
        for t in thresholds:
            self.assertEqual((scores >= t).tolist(), [False, False, True, True])

    def test_identical_decisions_are_weighted_by_configs(self):
        import pandas as pd
        s = bare([[1, 2, 3, 4, 5]], [np.arange(5)], [[1, 2, 3, 4, 5]])
        s.surprisal = lambda p, eps: p
        prob = np.full(len(s.pairs), 5.)
        choice = {"mixed": {"configs": [dict(eps=0, threshold=t) for t in (3, 4, 6)]}}
        self.assertEqual([n for _, n in hot_pairs(s, choice, "mixed", prob)], [2, 1])
        row = dict(fold=1, method="m", hours=1, precision=1, recall=1, tp=1, fp=0, fn=0, fp_per_hour=0,
                   latency_median_sec=None, asked=0)
        table = pd.DataFrame([dict(row, f1=.2, configs=2), dict(row, f1=.8, configs=1)])
        out = per_fold(table).iloc[0]
        self.assertEqual((out.f1, out.f1_low, out.f1_high, out.configs), (.2, .2, .8, 3))

    def test_tune_maxima_and_first_crossing_agree_with_short_sessions(self):
        seqs = [[2], [1, 2, 3, 4, 5], [1, 2, 3, 4]]
        s = bare(seqs, [np.arange(len(q)) for q in seqs], seqs)
        scores = np.array([2., 7.])
        peak = maxima(s, scores)
        self.assertEqual(peak.tolist(), [-np.inf, 7., 2.])
        for threshold in [0, 2, 5, 7]:
            np.testing.assert_equal(peak > threshold, np.isfinite(s.first_crossing(scores > threshold)))


if __name__ == "__main__":
    unittest.main()
