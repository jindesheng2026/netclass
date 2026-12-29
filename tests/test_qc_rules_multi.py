# -*- coding: utf-8 -*-
"""qc_rules 回归：合法 multi 不能被 S09 当非法题型改写成 solve。"""
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import qc_rules  # noqa: E402


class QcRulesMultiTest(unittest.TestCase):
    def test_S09_不把合法multi当非法题型(self):
        q = {
            "qtype": "multi",
            "stem": "下列说法正确的有（　）",
            "options": ["A. 甲", "B. 乙", "C. 丙", "D. 丁"],
            "answer": "AB、D",
            "analysis": "",
        }
        hits = qc_rules.judge_all(q, {})
        self.assertNotIn("S09", [h[0] for h in hits], "合法 multi 不应命中 S09")
        self.assertEqual(qc_rules.s09_bad_qtype(q, {}), (False, None))
        self.assertIsNone(qc_rules.fix_field("S09", q, {}))


if __name__ == "__main__":
    unittest.main(verbosity=2)
