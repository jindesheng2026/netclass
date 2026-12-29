# -*- coding: utf-8 -*-
"""export_doc 的分值汇总与「满分」文案一致性测试。

不依赖大库、不触碰 data\\app.db；需要 python-docx（导出 Word 的运行依赖）。
跑法：python -m unittest discover -s tests -v
"""
import os
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import docx  # noqa: E402
import export_doc  # noqa: E402


def q(qid=1, qtype="choice", score=5, stem="下列说法正确的是（　）", **kw):
    d = {
        "id": qid, "resource_id": 1, "qtype": qtype,
        "kind": "choice" if qtype in ("choice", "multi") else ("fill" if qtype == "fill" else "solve"),
        "stem": stem, "options": '["A. 甲", "B. 乙", "C. 丙", "D. 丁"]',
        "answer": "A", "analysis": "", "score": score, "images": "[]",
    }
    d.update(kw)
    return d


class ScoreSummaryTest(unittest.TestCase):
    def test_分值解析(self):
        self.assertEqual(export_doc._score_value("3"), 3.0)
        self.assertEqual(export_doc._score_value(2.5), 2.5)
        self.assertIsNone(export_doc._score_value(None))
        self.assertIsNone(export_doc._score_value(""))
        self.assertIsNone(export_doc._score_value("abc"))
        self.assertIsNone(export_doc._score_value(0))
        self.assertIsNone(export_doc._score_value(-2))
        self.assertIsNone(export_doc._score_value(float("nan")))

    def test_分值格式(self):
        self.assertEqual(export_doc._fmt_score(100), "100")
        self.assertEqual(export_doc._fmt_score(87.5), "87.5")
        self.assertEqual(export_doc._fmt_score(3.0), "3")

    def test_按实际分值汇总并统计未标分值(self):
        qs = [q(1, score=3), q(2, score="7.5"), q(3, score=""), q(4, score=None),
              q(5, score="bad"), q(6, score=0), q(7, score=-1)]
        s = export_doc.score_summary(qs)
        self.assertEqual(s, {"count": 7, "total": 10.5, "scored": 2, "unscored": 5})

    def test_空题列表(self):
        self.assertEqual(export_doc.score_summary([]),
                         {"count": 0, "total": 0.0, "scored": 0, "unscored": 0})


class SubtitleTest(unittest.TestCase):
    def test_写死的满分100改成实际分值(self):
        self.assertEqual(
            export_doc._normalize_subtitle("北师大版 · 难度 中 · 满分 100 分", 87, 20),
            "北师大版 · 难度 中 · 满分 87 分")

    def test_没有分值时去掉满分宣称(self):
        self.assertEqual(
            export_doc._normalize_subtitle("北师大版 · 难度 中 · 满分 100 分", 0, 20),
            "北师大版 · 难度 中")

    def test_满分在开头也不留多余分隔符(self):
        self.assertEqual(export_doc._normalize_subtitle("满分 100 分", 45.5, 10),
                         "满分 45.5 分")

    def test_共N题与剔除后题量对齐(self):
        self.assertEqual(export_doc._normalize_subtitle("专项训练 · 共 20 题", 60, 18),
                         "专项训练 · 共 18 题")

    def test_无宣称时保持原样(self):
        self.assertEqual(export_doc._normalize_subtitle("专项训练 · 共 20 题", 60, 20),
                         "专项训练 · 共 20 题")
        self.assertEqual(export_doc._normalize_subtitle("", 0, 0), "")


class SummaryLineTest(unittest.TestCase):
    def test_正常卷(self):
        self.assertEqual(export_doc._summary_line([q(1, score=3), q(2, score=7)]),
                         "本卷共 2 题，满分 10 分。")

    def test_部分题未标分值(self):
        line = export_doc._summary_line([q(1, score=3), q(2, score=None)])
        self.assertEqual(line, "本卷共 2 题，满分 3 分（其中 1 道题未标分值，未计入满分）。")

    def test_全部0分不写成满分0分(self):
        line = export_doc._summary_line([q(1, score=0), q(2, score=None)])
        self.assertEqual(line, "本卷共 2 题，题目暂未标注分值，未统计满分。")
        self.assertNotIn("满分 0 分", line)

    def test_跳过题干缺失题(self):
        line = export_doc._summary_line([q(1, score=3)], skipped=2)
        self.assertEqual(line, "本卷共 1 题（已跳过 2 道题干缺失题），满分 3 分。")

    def test_没有可用题(self):
        self.assertEqual(export_doc._summary_line([], skipped=2),
                         "本卷暂无可用题目（已跳过 2 道题干缺失题）。")


class BuildWordTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory(prefix="export-doc-test-")
        self._old_out = export_doc.OUT_DIR
        export_doc.OUT_DIR = self._tmp.name

    def tearDown(self):
        export_doc.OUT_DIR = self._old_out
        self._tmp.cleanup()

    def _texts(self, path):
        d = docx.Document(path)
        return "\n".join(p.text for p in d.paragraphs)

    def test_学生版副标题与正文一致且剔除题干缺失题(self):
        qs = [
            q(1, score=3, stem="下列说法正确的是（　）"),
            q(2, qtype="solve", score=7, stem="解方程 2x+1=5", options="[]"),
            q(3, score=5, stem="（题干缺失）原有题"),
        ]
        path = export_doc.build(
            qs, "七年级数学测试", with_answers=False,
            subtitle="七年级 数学 · 满分 100 分 · 共 5 题")
        text = self._texts(path)
        self.assertIn("七年级 数学 · 满分 10 分 · 共 2 题", text)
        self.assertIn("本卷共 2 题（已跳过 1 道题干缺失题），满分 10 分。", text)
        self.assertNotIn("满分 100 分", text)
        self.assertNotIn("共 5 题", text)

    def test_答案版同样使用实际满分(self):
        qs = [q(1, score=4), q(2, score=6)]
        path = export_doc.build(
            qs, "课堂练习", with_answers=True,
            subtitle="数学 · 满分 100 分")
        text = self._texts(path)
        self.assertIn("数学 · 满分 10 分", text)
        self.assertIn("参考答案与解析", text)
        self.assertNotIn("满分 100 分", text)

    def test_全部未标分值时不出现满分100(self):
        qs = [q(1, score=None), q(2, score="")]
        path = export_doc.build(
            qs, "专项训练", with_answers=False,
            subtitle="专项训练 · 共 2 题 · 满分 100 分")
        text = self._texts(path)
        self.assertIn("专项训练 · 共 2 题", text)
        self.assertIn("本卷共 2 题，题目暂未标注分值，未统计满分。", text)
        self.assertNotIn("满分 100 分", text)
        self.assertNotIn("满分 0 分", text)

    def test_空题列表也能生成且提示明确(self):
        path = export_doc.build([], "空卷", with_answers=False)
        text = self._texts(path)
        self.assertIn("本卷暂无可用题目。", text)


if __name__ == "__main__":
    unittest.main(verbosity=2)
