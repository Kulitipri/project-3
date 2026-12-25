import unittest

import numpy as np

from src.adaptive_questions import People
from src.config import load_config
from src.feedback_novelty import simulate
from src.feedback_robustness import Operator
from src.review_experiment import Common, block_range, metrics
from src.review_policy import Review, Stream
from tests.test_feedback_novelty import toy


def stream(labels, times=None, seqs=None, hist=None):
    cfg = load_config("configs/config_hpc.yaml")
    cfg["adaptive"]["delay_sec"] = 10
    n = len(labels)
    seqs = seqs or [[7]] * n
    d = toy(seqs, [any(y) for y in labels], times if times is not None else np.arange(n),
            labels, hist)
    return Stream(d, list(d.seqs), cfg)


def answers(values):
    it = iter(values)
    return lambda case, bad: next(it)


class TestReview(unittest.TestCase):
    def test_once_matches_reference(self):
        rng = np.random.default_rng(121)
        seqs = rng.integers(1, 25, size=(100, 3)).tolist()
        s = stream(rng.integers(2, size=(100, 3)), seqs=seqs)
        for p in (0, .05, .35):
            a, l, q = Review(s, People(p, 0, 13), "once").run()
            op = Operator(p, False, 0, np.random.default_rng(13))
            x, y, z = simulate(s.d, s.rare, .5, "mẫu", s.delay, True, hold=True, operator=op)
            np.testing.assert_array_equal(a, x)
            np.testing.assert_array_equal(l, z)
            self.assertEqual(sum(q), y.sum())

    def test_verification_counts_sequences_not_lines(self):
        for n, count in ((4, 1), (5, 2), (60, 2)):
            s = stream([[1, 1]] * n, seqs=[[9, 9]] * n)
            a, late, sent = Review(s, People(), "select").run()
            self.assertTrue(a.all())
            self.assertEqual(sent, [0, count])
            self.assertEqual(late[1], 9 if n == 4 else 13)

    def test_votes_arriving_after_end_and_crossing_boundary(self):
        s = stream([[1]] * 5, hist=[True] * 4 + [False])
        a, late, sent = Review(s, answers([False, True, True]), "select").run()
        self.assertEqual(sent, [1, 2])
        self.assertTrue(a.all())
        self.assertEqual(late[4], 20)

    def test_large_conflict_and_indivisible_pair(self):
        for budget, expected in ((2, 2), (3, 3), (4, 3), (5, 5)):
            s = stream([[0]] * 75)
            model = Review(s, answers([False, True, False, True, True]), "select", budget)
            a, _, sent = model.run()
            self.assertEqual(sum(sent), expected)
            self.assertEqual(a[-1], budget in (2, 5))
            if budget == 5:
                self.assertFalse(a[58])
                self.assertTrue(a[59])

    def test_first_positive_reason_wakes_multiple_pending(self):
        s = stream([[1], [0], [0, 1]], times=[0, 8, 9], seqs=[[99], [1], [1, 99]])
        a, l, _ = Review(s, People(), "select").run()
        self.assertTrue(a.all())
        self.assertEqual(l[-1], 1)

    def test_no_fuel_does_not_suppress_unseen(self):
        s = stream([[0]] * 5, seqs=[[3], [3], [8], [8], [8]])
        a, _, sent = Review(s, People(), "select", 1).run()
        self.assertEqual(sent, [0, 1])
        self.assertEqual(a.tolist(), [True, False, True, True, True])
        self.assertTrue(Review(s, People(), "select", 0).run()[0].all())

    def test_future_changes_do_not_affect_earlier_outputs(self):
        def until(labels):
            s = stream(labels, seqs=[[5]] * 6 + [[9], [5]], times=[0, 2, 3, 4, 7, 18, 19, 20])
            a, late, _ = Review(s, People(), "select").run()
            return a & (s.d.end + late <= 18)
        np.testing.assert_array_equal(until([[0]] * 8), until([[0]] * 6 + [[1], [1]]))

    def test_random_matches_counts_with_replacement_when_needed(self):
        s = stream([[1], [1], [0]], hist=[True, False, False])
        plan, repeats = s.random_plan([3, 2], 9)
        self.assertEqual(repeats, 2)
        self.assertEqual(Review(s, People(), "random", 5, plan).run()[2], [3, 2])

    def test_common_errors_persist_across_cases(self):
        person = Common(40, .5, 4)
        for k in range(40):
            self.assertEqual(person(((k,), 1), True), not person(((k,), 2), False))

    def test_late_false_positive_is_kept(self):
        s = stream([[1], [0], [1]])
        r = metrics(s.d, np.ones(3, bool), np.array([0, 5, 6]), [0, 1])
        self.assertEqual(r["strict"], .5)
        self.assertEqual(r["late"], 1)
        s.d.y[:] = 0
        self.assertTrue(np.isnan(metrics(s.d, np.ones(3, bool), np.zeros(3), [0, 1])["f1"]))

    def test_final_ranges_are_disjoint(self):
        cfg = load_config("configs/config_hpc.yaml")
        for system, block in zip(("liberty", "spirit", "thunderbird"), (52, 53, 41)):
            width = cfg["review"]["block_lines"]
            self.assertEqual(block_range(cfg, system), (block * width, (block + 1) * width))
        cfg["review"]["scored"]["spirit"].append(26)
        self.assertRaises(ValueError, block_range, cfg, "spirit")

    def test_final_pipeline_does_not_select_on_labels(self):
        import gzip
        import tempfile
        from pathlib import Path
        from src.hpc_compare import load
        from src.review_experiment import prepare, rows
        from src.review_results import summarize, verdict
        import pandas as pd

        with tempfile.TemporaryDirectory() as folder:
            cfg = load_config("configs/config_hpc.yaml")
            folder = Path(folder)
            cfg["review"].update(raw_lines={"sample": 120}, block_lines=100, scored={"sample": []},
                                 draws=2)
            cfg["paths"].update(hpc_raw=folder, review_interim=folder / "out")
            cfg["hpc"]["systems"] = {"sample": "sample.gz"}
            cfg["bgl"].update(window_lines=2, node_max_lines=2)
            with gzip.open(folder / "sample.gz", "wt") as f:
                for i in range(120):
                    label = "-" if i < 100 else "BAD"
                    f.write(f"{label} {i} d n m d h s hello\n")
            prepare(cfg, "sample")
            for kind in ("global", "node"):
                d, c, _, _ = load(cfg, "sample", kind)
                self.assertEqual(d.end[-1], 99)
                self.assertFalse(d.y.any())
                frame = pd.DataFrame(rows(Stream(d, c, cfg), "clean")).assign(system="sample", kind=kind)
                result = verdict(summarize(frame, cfg["review"]), cfg["review"])
                self.assertTrue(result.passed.isna().all())


class TestReserve(unittest.TestCase):
    def test_protection_not_reset_across_split(self):
        # 10 lượt cho 6 mẫu mới. Phần xác nhận chỉ được dùng 4 lần dù có chuyển tập.
        seqs = [[k] for k in range(6) for _ in range(6)]
        s = stream([[0]] * len(seqs), times=np.arange(len(seqs)) * 12,
                   seqs=seqs, hist=[True]*24 + [False]*12)
        for how, expected in (("reserve", 0), ("select", 1)):
            model = Review(s, People(), how, 10)
            a, _, sent = model.run()
            self.assertEqual(sum(sent), 10)
            self.assertEqual(sum(not rec.sent for rec in model.records.values()), expected)
            self.assertEqual(a[-1], bool(expected))

    def test_fifo_release_at_delayed_vote(self):
        seqs = [[k] for k in range(5) for _ in range(5)]
        s = stream([[0]]*25, times=[0]*25, seqs=seqs)
        m = Review(s, People(), "reserve", 10)
        _, _, sent = m.run()
        self.assertEqual(sent, [0, 9])
        self.assertEqual([r.sent for r in m.records.values()], [2,2,2,2,1])
        self.assertEqual(list(m.backlog), [4])

    def test_release_linear_before_first_reply(self):
        s = stream([[0]] * 5, times=[0, 1, 2, 3, 5])
        s.cfg["review"].update(confirm_initial_pct=0, confirm_max_pct=40)
        m = Review(s, People(), "reserve", 5)
        _, late, _ = m.run()
        self.assertEqual(m.confirmations, 1)
        # Đến giây 5 có đúng một lượt, không cần chờ giây 10.
        m = Review(s, People(), "reserve", 5)
        times = []
        send = m.send
        def record(t, *args):
            times.append(t)
            send(t, *args)
        m.send = record
        m.run()
        self.assertEqual(times, [0, 5])

    def test_tie_and_extras_respect_quota(self):
        for cap, expected, alert in ((4,2,True), (6,3,False), (10,5,True)):
            s = stream([[0]]*70)
            s.cfg["review"].update(confirm_initial_pct=40)
            m = Review(s, answers([False, True, False, True, True]), "reserve", cap)
            a, _, sent = m.run()
            self.assertEqual(sum(sent), expected)
            self.assertEqual(a[-1], alert)

    def test_reserve_does_not_look_ahead(self):
        def prefix(last):
            s = stream([[1]]*10+[[last]], times=[0]*5 + [2]*5 + [4000],
                       seqs=[[3]]*5 + [[7]]*5 + [[last+9]])
            a, late, _ = Review(s, People(), "reserve", 3).run()
            return (a & (s.d.end + late <= 21))[:-1]
        np.testing.assert_array_equal(prefix(0), prefix(1))

    def test_zero_and_small_caps_and_counters(self):
        from src.review_experiment import diagnostics
        rng = np.random.default_rng(777)
        seqs = rng.integers(1, 12, size=(72,3)).tolist()
        s = stream([[0]*3]*72, seqs=seqs)
        for cap in range(33):
            model = Review(s, People(.3, 0, cap), "reserve", cap)
            result = model.run()
            stats = diagnostics(model, result)
            self.assertLessEqual(stats["confirmations"], (cap*40)//100)
            self.assertEqual(stats["first"], min(11, cap-stats["confirmations"]))
            self.assertEqual(stats["blocked"], len(model.backlog))
            self.assertEqual(stats["unknown"]+stats["first"], 11)
            self.assertLessEqual(model.total, cap)
            if not cap:
                self.assertEqual(stats["fp_unknown"], 72)
