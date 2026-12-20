import unittest

import numpy as np

from src.adaptive_questions import AdaptiveQuestions, People, majority
from tests.test_feedback_novelty import score_new, toy

H = 3600.0


class AdaptiveTests(unittest.TestCase):
    def build(self, y, seqs=None, step=2 * H, people=None, content=None, line=True, **kw):
        seqs = seqs or [[9]] * len(y)
        labels = [[v if e == 9 else 0 for e in s] for s, v in zip(seqs, y)] if line else None
        d = toy(seqs, y, np.arange(len(y)) * step, line_labels=labels)
        return AdaptiveQuestions(d, score_new(d, {9}), 0.5, H, people or People(), content=content, **kw)

    def test_benign_template_is_reported_once(self):
        alert, asked, _ = self.build([0] * 9).run()
        self.assertEqual(alert.tolist(), [True] + [False] * 8)
        self.assertEqual(asked.tolist(), [2] + [0] * 8)

    def test_held_sequences_follow_the_answer(self):
        for label in (0, 1):
            alert, _, late = self.build([label] * 3, step=H / 4).run()
            self.assertEqual(alert.tolist(), [True, bool(label), bool(label)])
            self.assertEqual(late.tolist(), [0, 0.75 * H, 0.5 * H] if label else [0, 0, 0])

    def test_wrong_first_answer_is_corrected_by_recheck(self):
        class FirstWrong(People):
            n = 0

            def __call__(self, case, bad):
                self.n += 1
                return bad != (self.n == 1)

        alert, _, _ = self.build([1] * 30, people=FirstWrong(), first=1, base=2).run()
        self.assertFalse(alert[1])
        self.assertTrue(alert[6:].all())

    def test_mixed_template_is_split_by_content_not_by_mistake(self):
        y = [0, 1] * 10
        content = [np.array([v]) for v in y]
        q = self.build(y, content=content, base=2)
        alert, _, _ = q.run()
        self.assertTrue(q.topics[(9,)].split)
        self.assertEqual(alert[12:].tolist(), [bool(v) for v in y[12:]])
        q = self.build([0] * 40, content=[np.array([i % 2]) for i in range(40)], base=2)
        q.run()
        self.assertFalse(q.topics[(9,)].split)

    def test_mixed_sequence_labels_reach_count_level(self):
        seqs = [[9], [9, 9]] * 15
        y = [0, 1] * 15
        q = self.build(y, seqs=seqs, line=False, base=2)
        alert, _, _ = q.run()
        self.assertEqual(alert[-8:].tolist(), [bool(v) for v in y[-8:]])
        self.assertEqual({k[0] for k in q.topics}, {9, "bộ", "đếm"})

    def test_future_labels_do_not_change_earlier_decisions(self):
        rng = np.random.default_rng(0)
        for trial in range(30):
            n, cut = 60, 30
            y = rng.integers(0, 2, n)
            seqs = [[9] * int(k) for k in rng.integers(1, 4, n)]
            z = y.copy()
            z[cut:] = 1 - z[cut:]
            a, b = (self.build(v.tolist(), seqs=seqs, line=False, step=H / 3, base=2) for v in (y, z))
            (x, _, lx), (w, _, lw) = a.run(), b.run()
            # cảnh báo đã gửi trước thời điểm câu trả lời đầu tiên về chuỗi sau mốc
            early = (cut * H / 3) + H
            sent = lambda q, al, la: (al & (q.d.end + la < early))[:cut]
            np.testing.assert_equal(sent(a, x, lx), sent(b, w, lw))

    def test_people_repeat_mistakes_only_on_the_same_case(self):
        p = People(0.3, 1.0, 1)
        first = [p(i, True) for i in range(300)]
        self.assertEqual(first, [p(i, True) for i in range(300)])
        self.assertAlmostEqual(1 - np.mean(first), 0.3, delta=0.08)
        self.assertIsNone(majority([True, False]))


if __name__ == "__main__":
    unittest.main()
