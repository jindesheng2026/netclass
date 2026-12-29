# -*- coding: utf-8 -*-
"""质检的测试面。

接口只有两个：`quality_gate.check_q(q)` 与 `db.connect(path)`。
不碰 data\\app.db（2.1 GB、114 万题），全部在临时库里跑。

跑法：python -m unittest discover -s tests -v
"""
import os
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import db as dbm  # noqa: E402
import normalize  # noqa: E402
import quality_gate as qg  # noqa: E402


def q(**kw):
    base = dict(
        id=1, resource_id=1, seq=1, qtype="choice",
        stem="下列各数中，最小的是（　）",
        options='["A. -3", "B. 0", "C. 1", "D. 2"]',
        answer="A", analysis="", _subject="数学",
    )
    base.update(kw)
    return base


class CheckQTest(unittest.TestCase):
    def flags(self, **kw):
        return {code: sev for code, sev, _d in qg.check_q(q(**kw))}

    def test_干净题不报(self):
        self.assertEqual(self.flags(), {})

    def test_空题干(self):
        self.assertIn("empty_stem", self.flags(stem=""))

    def test_答案就是题干(self):
        self.assertIn("ans_is_stem", self.flags(
            stem="计算 12+8 的值并说明理由", answer="计算 12+8 的值并说明理由"))

    def test_题干吞进下一题_数学判block(self):
        stem = "计算下列各式的值，写出计算过程，注意符号与括号。" * 3 + "\n5．求 x 的值"
        f = self.flags(stem=stem, seq=1)
        self.assertEqual(f.get("stem_next_q"), 1)

    def test_题干吞进下一题_语文只warn(self):
        f = self.flags(stem="阅读下面材料，回答问题。" * 5 + "\n5．作者为什么这样说", seq=1, _subject="语文")
        self.assertEqual(f.get("stem_next_q"), 2)

    def test_选项缺失(self):
        self.assertIn("opt_bad", self.flags(options="[]"))

    def test_字体塌陷(self):
        self.assertIn("fffd", self.flags(stem="下列各数\ufffd中最小的是（　）"))

    def test_选项混进题干_选项齐全降warn(self):
        f = self.flags(stem="下列各数中最小的是 A. -3 B. 0 C. 1 D. 2")
        self.assertEqual(f.get("mix_opt"), 2)

    def test_选项混进题干_选项缺失升block(self):
        f = self.flags(stem="下列各数中最小的是 A. -3 B. 0 C. 1 D. 2", options="[]")
        self.assertEqual(f.get("mix_opt"), 1)

    def test_题干悬空结尾(self):
        self.assertEqual(self.flags(stem="观察下面的图形，回答问题如下：").get("stem_tail_open"), 2)


class ParseGateRulesTest(unittest.TestCase):
    """2026-12-29 解析入库防同类缺陷（Q37–Q43）：每条都要 active sev=1 阻断。"""

    def flags(self, **kw):
        return {code: sev for code, sev, _d in qg.check_q(q(**kw))}

    def test_答案纯图(self):
        for args in (
            dict(qtype="fill", options="[]", answer="【IMG:p1.png】"),
            dict(qtype="choice", stem="下列各数中，最小的是（　）", answer="【IMG:a.png】．"),
            dict(qtype="judge", options="[]", answer="【FIG:a.png】"),
            dict(qtype="multi", answer="【IMG:a.png】【IMG:b.png】"),
        ):
            f = self.flags(**args)
            self.assertEqual(f.get("ans_img_only"), 1, args)

    def test_答案图文混合不算纯图(self):
        f = self.flags(qtype="solve", options="[]", stem="解方程：x+1=2", answer="x=1 【IMG:p1.png】")
        self.assertNotIn("ans_img_only", f)
        self.assertNotIn("ans_placeholder", f)

    def test_占位答案(self):
        for ans in ("见解析", "见详解", "略", "详见解析", "答案略", "无答案", "见答案", "/"):
            f = self.flags(qtype="fill", options="[]", answer=ans)
            self.assertEqual(f.get("ans_placeholder"), 1, ans)

    def test_填空多小问_题干或答案(self):
        f = self.flags(qtype="fill", options="[]", stem="计算：\n（1）3+2\n（2）4+5", answer="5；9")
        self.assertEqual(f.get("fill_subparts"), 1)
        f2 = self.flags(qtype="fill", options="[]", stem="计算下面各题，把结果填在横线上：", answer="（1）5；（2）9")
        self.assertEqual(f2.get("fill_subparts"), 1)
        f3 = self.flags(qtype="fill", options="[]", stem="计算：\n（１）3+2\n（２）4+5", answer="5；9")
        self.assertEqual(f3.get("fill_subparts"), 1)

    def test_填空单小问不误报(self):
        f = self.flags(qtype="fill", options="[]",
                       stem="分式方程 (x+m)/(x−2)+(1)/(2−x)=3 有增根，则 m=____", answer="-1")
        self.assertNotIn("fill_subparts", f)

    def test_解答题题干含填空线(self):
        for stem in ("已知 x＝2，则 x² 的值为 ______．", "解方程并填空：x+1=（　）", "求值：2+3=( )"):
            f = self.flags(qtype="solve", options="[]", stem=stem, answer="4")
            self.assertEqual(f.get("solve_blank"), 1, stem)

    def test_解答题含小问序号不误报(self):
        f = self.flags(qtype="solve", options="[]",
                       stem="已知函数 f(x)=x+1，\n（1）求 f(2)；\n（2）求 f(3)。", answer="3；4")
        self.assertNotIn("solve_blank", f)

    def test_页码页脚混入(self):
        for stem in (
            "题干 第2页 后面还有内容，请回答下列问题。",
            "已知 x 的值，求代数式的值，注意运算顺序。 第 3 页，共 24 页",
            "已知 x 的值，求代数式的值，注意运算顺序。 共 24 页",
            "若关于 x 的不等式组无解，则满 0 − − 第 ≤ 25 页 不等式与不等式组·4 足条件的是（）",
        ):
            f = self.flags(stem=stem)
            self.assertEqual(f.get("page_leak"), 1, stem)
        f = self.flags(options='["A. 30","B. 24","C. 18","D. 15 页"]')
        self.assertEqual(f.get("page_leak"), 1)
        # 正文正常提到教材页码不算页脚
        f = self.flags(stem="阅读材料：北师大版教材九年级上册第39页介绍了赵爽弦图，请回答问题。")
        self.assertIsNone(f.get("page_leak"))

    def test_试卷头混入题干(self):
        for stem in (
            "绝密★启用前 2024年数学试卷 下列各数中最小的是（　）",
            "姓名：张三 班级：七（1）班 下列各数中最小的是（　）",
            "注意事项：1．答题前填写姓名。 下列各数中最小的是（　）",
            "2024—2025学年度第一学期期中考试 下列各数中最小的是（　）",
        ):
            f = self.flags(stem=stem)
            self.assertEqual(f.get("page_leak"), 1, stem)

    def test_选择题答案字母异常(self):
        for qt, ans in (("choice", "ACD"), ("choice", ""), ("choice", "√"),
                        ("choice", "答案A"), ("choice", "A."), ("multi", "AA"),
                        ("multi", ""), ("judge", "可能")):
            f = self.flags(qtype=qt, answer=ans, has_answer=1)
            self.assertEqual(f.get("choice_ans_bad"), 1, "%s/%s" % (qt, ans))

    def test_选择题答案合法不误报(self):
        for qt, ans, has in (("choice", "A", 1), ("choice", "Ｂ", 1),
                             ("multi", "AB、D", 1), ("judge", "对", 1),
                             ("choice", "", 0), ("fill", "", 0)):
            f = self.flags(qtype=qt, answer=ans, has_answer=has)
            self.assertNotIn("choice_ans_bad", f, "%s/%s" % (qt, ans))

    def test_题干混入下一题与分卷答案标记(self):
        for stem in (
            "求下列各题的值，写出过程。\n5．求 x 的值",
            "求下列各题的值，写出过程。\n第Ⅱ卷 二、填空题",
            "求下列各题的值，写出过程。\n分卷 一",
            "求下列各题的值，写出过程。\n答案：A",
            "求下列各题的值，写出过程。题干中混入【详解】解析内容",
        ):
            f = self.flags(qtype="solve", options="[]", stem=stem, answer="3")
            self.assertEqual(f.get("split_or_next_q"), 1, stem)


class NormalizeTest(unittest.TestCase):
    def test_身份档保留标点与数字(self):
        self.assertEqual(normalize.stem_key("甲 乙，丙"), "甲乙，丙")
        self.assertEqual(normalize.stem_key("【IMG:a.png】3.5"), "3.5")

    def test_身份档不会把小数与整数混为一题(self):
        self.assertNotEqual(normalize.stem_key("3.5"), normalize.stem_key("35"))

    def test_模糊档剥标点(self):
        self.assertEqual(normalize.match_key("3.5"), "35")

    def test_指纹长度(self):
        self.assertEqual(len(normalize.fingerprint("一二三四五六七八九十一二三四五六七八")), 14)

    def test_卷名去修饰词(self):
        self.assertEqual(normalize.paper_name_key("七年级数学（教师版） .docx"), "七年级数学")

    def test_判分文本折叠全半角且保留标点(self):
        self.assertEqual(normalize.answer_text("Ａ，Ｂ"), "a,b")


class DbSeamTest(unittest.TestCase):
    """db.connect(path) 是缝：一个 adapter 连生产库，一个连临时库。"""

    def test_临时库能跑scan且不碰生产库(self):
        tmp = os.path.join(tempfile.mkdtemp(prefix="netclass-test-"), "t.db")
        conn = dbm.connect(tmp)
        try:
            self.assertNotEqual(os.path.abspath(tmp), os.path.abspath(dbm.DB_PATH))
            conn.executescript("""
                CREATE TABLE resources(id INTEGER PRIMARY KEY, subject TEXT, grade TEXT);
                CREATE TABLE questions(
                    id INTEGER PRIMARY KEY, resource_id INTEGER, seq INTEGER,
                    qtype TEXT, stem TEXT, options TEXT, answer TEXT, analysis TEXT,
                    points TEXT, has_answer INTEGER DEFAULT 1, pickable INTEGER DEFAULT 1);
                INSERT INTO resources(id, subject) VALUES(7, '数学');
                INSERT INTO questions VALUES(1, 7, 1, 'choice', '', '["A. 1", "B. 2"]', 'A', '', NULL, 1, 1);
                INSERT INTO questions VALUES(2, 7, 2, 'choice', '下列各数中最小的是（　）',
                    '["A. -3", "B. 0"]', 'A', '', NULL, 1, 1);
            """)
            hits = qg.scan_rid(conn, 7, source="test")
            self.assertTrue(hits, "空题干应当被判出来")
            self.assertEqual({h[2] for h in hits}, {"empty_stem"})
            n = conn.execute("select count(*) from quality_flags").fetchone()[0]
            self.assertEqual(n, len(hits))
        finally:
            conn.close()
            os.remove(tmp)


if __name__ == "__main__":
    unittest.main(verbosity=2)
