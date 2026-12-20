import unittest

import numpy as np
import pandas as pd

from src.hpc_prepare import parse_block, qualifies
from src.template_semantics import online_scores


class HpcTests(unittest.TestCase):
    def test_block_rule(self):
        h = dict(block_lines=1000, min_alert_lines=100, min_parts_with_alerts=6)
        a = np.zeros(1000, bool)
        self.assertFalse(qualifies(a, h))
        a[::5] = True
        self.assertTrue(qualifies(a, h))
        self.assertFalse(qualifies(a[:900], h))
        a[400:500] = False
        self.assertFalse(qualifies(a, h))

    def test_parse_fields_and_content(self):
        class Miner:
            class masker:
                mask = staticmethod(lambda s: s)

            class drain:
                clusters = []

                @staticmethod
                def add_log_message(s):
                    return (type("C", (), {"cluster_id": 1 if "error" in s else 2}), None)

        lines = [b"- 10 2005.01.01 n1 Jan 1 00:00:00 n1/n1 cron[3]: error 5 disk\n", b"X 11 2005.01.01 n2 Jan 1 00:00:01 n2/n2 cron[4]: error 6 disk\n",
                 b"- 12 2005.01.01 n1 Jan 1 00:00:02 n1/n1 ok\n", b"broken\n"]
        d, _ = parse_block(lines, Miner)
        self.assertEqual(d["y"].tolist(), [0, 1, 0])
        self.assertEqual(d["node"].tolist(), [0, 1, 0])
        self.assertEqual(d["key"].tolist(), [1, 1, 2])
        self.assertEqual(d["content"].tolist(), [0, 0, 1])

    def test_semantic_score_ignores_answers_not_yet_received(self):
        rng = np.random.default_rng(0)
        m = pd.DataFrame({"t": np.arange(60) * 10.0, "bad": rng.integers(0, 2, 60)})
        x = rng.normal(size=(60, 4))
        a = online_scores(x, m, 30, 50)
        m.loc[40:, "bad"] = 1 - m.loc[40:, "bad"]
        b = online_scores(x, m, 30, 50)
        np.testing.assert_allclose(a[:45], b[:45])
        self.assertFalse(np.allclose(a[46:], b[46:]))


if __name__ == "__main__":
    unittest.main()
