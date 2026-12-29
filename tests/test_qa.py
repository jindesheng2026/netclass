# -*- coding: utf-8 -*-
"""qa 的测试面：注册表解析、四道判据的金标准、写库与修复。

不碰 data\\app.db；用临时库造卷。

跑法：python -m unittest discover -s tests -v
"""
import json
import os
import sqlite3
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import qa  # noqa: E402


def make_db(rows, subject="数学"):
    """临时库：一张 resources + 一张 questions，字段与生产库同名。"""
    path = os.path.join(tempfile.mkdtemp(prefix="qa-test-"), "t.db")
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.executescript("""
        CREATE TABLE resources(id INTEGER PRIMARY KEY, subject TEXT, grade TEXT);
        CREATE TABLE questions(
            id INTEGER PRIMARY KEY, resource_id INTEGER, seq INTEGER, qtype TEXT,
            stem TEXT, options TEXT, answer TEXT, analysis TEXT, points TEXT,
            has_answer INTEGER DEFAULT 1, pickable INTEGER DEFAULT 1);
    """)
    conn.execute("INSERT INTO resources(id, subject) VALUES(7, ?)", (subject,))
    for r in rows:
        conn.execute("""INSERT INTO questions(id,resource_id,seq,qtype,stem,options,answer,analysis,pickable)
                        VALUES(?,7,?,?,?,?,?,?,1)""", r)
    qa.seed(conn)
    return conn, path


def ok_row(qid, seq=1, stem="下列各数中，最小的是（　）", options='["A. -3","B. 0"]', answer="A"):
    return (qid, seq, "choice", stem, options, answer, "")


class RegistryTest(unittest.TestCase):
    def setUp(self):
        self.conn, self.path = make_db([ok_row(1)])

    def tearDown(self):
        self.conn.close()
        os.remove(self.path)

    def test_每条登记的判据都能解析到函数(self):
        # py_filter 为空的是「按卷算」的（R12），单题判据必须个个解析得到
        rows = self.conn.execute(
            "SELECT code, py_filter FROM issue_registry WHERE py_filter<>''").fetchall()
        self.assertGreaterEqual(len(rows), 20)
        for code, fn in rows:
            self.assertIsNotNone(qa.load_policy(self.conn, gate=False) and True)
        policy = qa.load_policy(self.conn, gate=False)
        # R12/Q34/Q35/Q36/R17 是按卷统计或仅作追踪口径，不吃单题函数
        no_single = {"R12", "Q34", "Q35", "Q36", "R17"}
        for p in policy:
            if p["code"] not in no_single:
                self.assertTrue(callable(p["fn"]), "%s 的判据没解析到函数" % p["code"])

    def test_解析不到函数时必须报错而不是静默漏判(self):
        with self.assertRaises(qa.PolicyError):
            qa._resolve("py_没有这个函数", "issue")

    def test_结构判据至少十三条且flag不重名(self):
        self.assertGreaterEqual(len(qa.STRUCTURAL), 13)
        flags = [f for _c, f, _n, _fn, _s in qa.STRUCTURAL]
        self.assertEqual(len(flags), len(set(flags)))

    def test_入库闸只跑gate等于1的(self):
        gate_codes = {p["code"] for p in qa.load_policy(self.conn, gate=True)}
        all_codes = {p["code"] for p in qa.load_policy(self.conn, gate=False)}
        self.assertTrue({"Q01", "Q13", "R01", "R07", "R09", "R12", "R13"} <= gate_codes)
        # R03/R08/R15/R16 只做巡检追踪，不许在闸里（打开会改变入库结果）
        self.assertFalse({"R03", "R08", "R15", "R16"} & gate_codes)
        self.assertTrue({"R03", "R08", "R15", "R16"} <= all_codes)


class AuditTest(unittest.TestCase):
    def tearDown(self):
        if getattr(self, "conn", None):
            self.conn.close()
            os.remove(self.path)

    def flags(self, rows, subject="数学"):
        self.conn, self.path = make_db(rows, subject)
        return {(f["qid"], f["flag"], f["sev"]) for f in qa.audit(self.conn, 7)}

    def test_干净题一条不报(self):
        self.assertEqual(self.flags([ok_row(1)]), set())

    def test_空题干与选项缺失同时命中(self):
        got = self.flags([(1, 1, "choice", "", "[]", "A", "")])
        # Q15 bare_stem 后补：空题干同时落 empty_stem / bare_stem / opt_bad
        self.assertEqual(got, {(1, "empty_stem", 1), (1, "bare_stem", 1), (1, "opt_bad", 1)})

    def test_页脚冒充题走R13(self):
        got = self.flags([(1, 1, "choice", "第 3 页，共 24 页", '["A. 1","B. 2"]', "A", "")])
        self.assertEqual(got, {(1, "issue_r13", 1)})

    def test_R07不给选项齐全的题扣帽子(self):
        # 旧闸只看「尾部括号 + 答案单个字母」，全库会误判 5.3 万条 options 齐全的题
        got = self.flags([(1, 1, "choice", "下列说法中，正确的是（　）",
                           '["A. 甲","B. 乙","C. 丙","D. 丁"]', "A", "")])
        self.assertEqual(got, set())

    def test_题干只剩选项走R09(self):
        stem = "A．甲\nB．乙\nC．丙"
        got = self.flags([(1, 1, "choice", stem, '["A. 1","B. 2"]', "A", "")])
        self.assertIn((1, "issue_r09", 1), got)

    def test_卷内重复题只留seq最小的一条(self):
        stem = "把一个长方形平均分成四份，每一份是它的几分之几（　）"
        opts = '["A. 1/2","B. 1/4"]'
        got = self.flags([(1, 1, "choice", stem, opts, "B", ""),
                          (2, 2, "choice", stem, opts, "B", "")])
        self.assertIn((2, "issue_r12_dup", 1), got)
        self.assertNotIn((1, "issue_r12_dup", 1), got)

    def test_R01只在数理化生效(self):
        stem = "如图，已知\n1\nA B C\n求证两线平行。这是一道足够长的几何题，题干超过十二个字。"
        rows = [(1, 1, "solve", stem, "[]", "", "")]
        self.assertTrue(any(f[1] == "issue_r01" for f in self.flags(rows, "数学")))
        self.assertFalse(any(f[1] == "issue_r01" for f in self.flags(rows, "语文")))

    def test_R01闸用双条件而issue_scan只认碎片行(self):
        # 只有数字碎片行、没有断字母 → issue_scan 的 py_frag_111 会报，闸不该报
        only_frag = "计算下列各题。\n1 1 1 1\n请写出过程并说明理由，注意运算顺序。"
        self.assertTrue(qa._issue_filters()["py_frag_111"](only_frag, "", ""))
        self.assertFalse(qa.r01_frag({"stem": only_frag}, {}))


class SaveRepairTest(unittest.TestCase):
    def tearDown(self):
        if getattr(self, "conn", None):
            self.conn.close()
            os.remove(self.path)

    def test_block出池_warn只记标记(self):
        self.conn, self.path = make_db([
            (1, 1, "choice", "", '["A. 1","B. 2"]', "A", ""),                 # empty_stem → block
            (2, 2, "choice", "下列各数中，最小的是（　）如下：", '["A. 1","B. 2"]', "A", ""),  # tail_open → warn
        ])
        fs = qa.audit(self.conn, 7)
        n = qa.save(self.conn, fs, source="test")
        self.assertEqual(n, len(fs))
        picked = dict(self.conn.execute("SELECT id, pickable FROM questions"))
        self.assertEqual(picked[1], 0)
        self.assertEqual(picked[2], 1)
        sev = dict(self.conn.execute("SELECT flag, sev FROM quality_flags WHERE qid=2"))
        self.assertEqual(sev.get("stem_tail_open"), 2)

    def test_同题同flag覆盖不再插第二条(self):
        self.conn, self.path = make_db([(1, 1, "choice", "", '["A. 1","B. 2"]', "A", "")])
        qa.save(self.conn, qa.audit(self.conn, 7), source="a")
        qa.save(self.conn, qa.audit(self.conn, 7), source="b")
        n = self.conn.execute("SELECT count(*) FROM quality_flags WHERE qid=1 AND flag='empty_stem'").fetchone()[0]
        self.assertEqual(n, 1)
        src = self.conn.execute("SELECT source FROM quality_flags WHERE qid=1 AND flag='empty_stem'").fetchone()[0]
        self.assertEqual(src, "b")

    def test_repair补回选项后才落issue_r07_fixed(self):
        stem = "下列说法中，正确的是（　）"
        self.conn, self.path = make_db([(1, 1, "choice", stem, "[]", "A", "")])
        fs = [{"qid": 1, "rid": 7, "flag": "issue_r07_fixed", "sev": 0,
               "detail": "R07 入库时从原卷文本层补回 4 个选项（曾漏抓）",
               "patch": {"options": ["A. 甲", "B. 乙", "C. 丙", "D. 丁"]}}]
        self.assertEqual(qa.repair(self.conn, fs), 1)
        opts = json.loads(self.conn.execute("SELECT options FROM questions WHERE id=1").fetchone()[0])
        self.assertEqual(len(opts), 4)


if __name__ == "__main__":
    unittest.main(verbosity=2)