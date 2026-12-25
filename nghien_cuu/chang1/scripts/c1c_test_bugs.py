"""Test TÁI HIỆN các lỗi của AdaptiveQuestions. Mỗi test khẳng định hành vi HIỆN TẠI (đạt = lỗi có thật). Chạy từ thư mục gốc:
python nghien_cuu/chang1/scripts/c1c_test_bugs.py"""
import unittest
from c1c_common import *
from c1c_common import Logged as Q
from tests.test_feedback_novelty import toy
H = 3600.0


def make(seqs, y, end, labels, new, content=None, hist=None, people=None, **kw):
    d = toy(seqs, y, np.array(end) * H, line_labels=labels, hist=hist)
    f = np.concatenate([np.isin(s, list(new)).astype(float) for s in d.seqs])
    return Q(d, f, .5, 24 * H, people or People(), content=content, **kw)


class Bugs(unittest.TestCase):
    def test_1_wait_on_first_pending_topic_only(self):
        """Mẫu 9 (xấu) hỏi lúc 0h, trả lời lúc 24h. Mẫu 5 (lành) hỏi lúc 23h, trả lời lúc 47h. Chuỗi [5, 9] lúc 23,5h phải được báo lúc 24h;
        mã hiện tại chỉ chờ mẫu 5 nên báo lúc 47h. simulate() của bước 17 báo đúng lúc 24h."""
        from src.feedback_novelty import simulate
        q = make([[9], [5], [5, 9]], [1, 0, 1], [0, 23, 23.5], [[1], [0], [0, 1]], {5, 9})
        a, _, late = q.run()
        self.assertTrue(a[2]); self.assertAlmostEqual(late[2] / H, 23.5)  # đáng lẽ 0,5 giờ
        f = np.ones(4)
        self.assertAlmostEqual(simulate(q.d, f, .5, "mẫu", 24 * H, True, hold=True)[2][2] / H, 0.5)

    def test_2_contradiction_is_silent_and_never_revisited(self):
        """Mẫu lành 10 lần rồi chuyển xấu. Mọi chuỗi xấu tới trước khi mâu thuẫn được xử lý xong bị bỏ qua và không bao giờ báo lại,
        kể cả chuỗi mà chính người vận hành đã trả lời 'xấu'."""
        n = 40
        y = [0] * 8 + [1] * (n - 8)
        end = [0] + [48 + i for i in range(n - 1)]
        content = [np.array([v]) for v in y]
        q = make([[9]] * n, y, end, [[v] for v in y], {9}, content=content)
        a, asked, late = q.run()
        case = [x for x in q.log if x[4] == "hỏi lại"][0][1]
        self.assertEqual((y[case], bool(a[case])), (1, False))  # người vận hành đã nói chuỗi này xấu, hệ thống vẫn không báo
        self.assertTrue(q.topics[(9,)].split)
        self.assertGreater(int((~a & (np.array(y) == 1)).sum()), 20)

    def test_3_split_forgets_answers(self):
        """Sau khi tách, các câu trả lời đã có ở mức thô không chuyển xuống mức mịn: hỏi lại từ đầu cùng nội dung đã được xác nhận."""
        y = [0] * 5 + [1] * 5 + [0, 1] * 5
        n = len(y)
        q = make([[9]] * n, y, [i * 60 for i in range(n)], [[v] for v in y], {9}, content=[np.array([v]) for v in y], base=2)
        q.run()
        known = {int(q.content[i][0]) for i in q.topics[(9,)].answers}
        again = {k[1][0] for k in q.topics if len(k) == 2}
        self.assertEqual(known & again, {0, 1})
        self.assertEqual(sum(len(x[3]) == 2 and x[4] == "mới" for x in q.log), 4)  # 4 lượt hỏi thừa cho 2 nội dung đã rõ

    def test_4_content_key_is_a_set_so_topics_multiply(self):
        """Mức mịn dùng TẬP nội dung trong chuỗi: 4 nội dung sinh tới 15 khoá; mỗi khoá hỏi 2 người."""
        import itertools
        subsets = [s for r in range(1, 5) for s in itertools.combinations(range(4), r)]
        seqs = [[9], [9]] + [[9] * len(s) for s in subsets] * 2
        cont = [np.array([0]), np.array([3])] + [np.array(s) for s in subsets] * 2
        lab = [(c == 3).astype(int).tolist() for c in cont]
        y = [int(any(v)) for v in lab]
        q = make(seqs, y, [i * 100 for i in range(len(seqs))], lab, {9}, content=cont, base=2)
        q.run()
        fine = [k for k in q.topics if len(k) == 2]
        self.assertGreaterEqual(len(fine), 14)

    def test_5_questions_during_eval_booked_to_tune(self):
        """asked[] gắn với chuỗi được hỏi, không với lúc hỏi: câu hỏi làm rõ đặt trong eval về chuỗi thuộc tune không vào asked_eval."""
        y = [0, 1, 1]
        q = make([[9]] * 3, y, [0, 30, 100], [[v] for v in y], {9}, content=[np.array([v]) for v in y], hist=[True, False, False], first=1, base=2)
        _, asked, _ = q.run()
        t0 = q.d.end[q.d.ev].min()
        asked_in_eval = sum(x[0] >= t0 for x in q.log)
        self.assertGreater(asked_in_eval, asked[q.d.ev].sum())

    def test_6_answers_after_end_of_log_still_score(self):
        """Log kết thúc ở giờ 2, câu trả lời về ở giờ 24: chuỗi giữ vẫn được tính là phát hiện đúng."""
        q = make([[9]] * 3, [1] * 3, [0, 1, 2], [[1]] * 3, {9})
        a, _, late = q.run()
        self.assertTrue(a.all()); self.assertGreater((q.d.end + late).max(), q.d.end.max())

    def test_ok_no_sequence_is_held_forever(self):
        """KHÔNG phải lỗi: với trả lời đúng hoặc sai ngẫu nhiên, sau run() mọi khoá đều có kết luận và không còn chuỗi bị giữ."""
        rng = np.random.default_rng(0)
        for s in range(200):
            n = 60
            seqs = [rng.choice([5, 7, 9], rng.integers(1, 4)) for _ in range(n)]
            lab = [rng.integers(0, 2, len(x)).tolist() for x in seqs]
            q = make(seqs, [int(any(v)) for v in lab], np.sort(rng.random(n) * 200), lab, {5, 7, 9}, content=[rng.integers(0, 3, len(x)) for x in seqs],
                     people=People(.3, .5, s), base=2)
            a, asked, _ = q.run()
            self.assertTrue(all(not t.held and not t.open and (t.split or t.bad is not None) for t in q.topics.values()))
            self.assertEqual(asked.sum(), len(q.log))  # mọi lượt hỏi đều được đếm

    def test_7_always_disagreeing_case(self):
        """Một chuỗi mà hai người luôn trái nhau: số phiếu lẻ nên dừng sau 3 lượt, không lặp vô hạn (KHÔNG phải lỗi)."""
        class Alt(People):
            n = 0
            def __call__(self, case, bad):
                self.n += 1
                return self.n % 2 == 0
        q = make([[9]], [1], [0], [[1]], {9}, people=Alt()); q.run()
        self.assertEqual(len(q.log), 3)


if __name__ == "__main__":
    unittest.main(verbosity=2)
