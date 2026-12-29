# -*- coding: utf-8 -*-
"""tools/audit_pool_health.py 的测试面（纯函数 + 临时 sqlite 小库）。

不碰 data\\app.db（1.5 GB 生产库），全部在临时库里跑。
跑法：python -m unittest discover -s tests -v
"""
import contextlib
import io
import json
import os
import sqlite3
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))

import audit_pool_health as aph  # noqa: E402


# ---------------------------------------------------------------------------
# 纯函数测试
# ---------------------------------------------------------------------------

class ParseQuestionIdsTest(unittest.TestCase):
    def test_正常列表与字符串题号(self):
        self.assertEqual(aph.parse_question_ids('[1, "2", 3, 4.0, true, null, "x"]'),
                         [1, 2, 3, 4])
        self.assertEqual(aph.parse_question_ids([5, "6", False]), [5, 6])

    def test_空值与坏JSON(self):
        self.assertEqual(aph.decode_question_ids(None), ([], True))
        self.assertEqual(aph.decode_question_ids(""), ([], True))
        self.assertEqual(aph.decode_question_ids("not json"), ([], False))
        self.assertEqual(aph.decode_question_ids('{"id": 1}'), ([], False))
        self.assertEqual(aph.parse_question_ids("not json"), [])

    def test_重复题号保留(self):
        self.assertEqual(aph.parse_question_ids("[7, 7, 8]"), [7, 7, 8])


class DuplicateSummaryTest(unittest.TestCase):
    def test_重复次数口径(self):
        s = aph.duplicate_summary([1, 1, 2, 3, 3, 3])
        self.assertEqual(s["refs"], 6)
        self.assertEqual(s["unique_refs"], 3)
        self.assertEqual(s["duplicate_occurrences"], 3)
        self.assertEqual(s["duplicate_qids"], 2)
        self.assertEqual(s["duplicate_pairs"], 4)
        self.assertEqual(s["max_repeat"], 3)

    def test_空列表(self):
        s = aph.duplicate_summary([])
        self.assertEqual(s["refs"], 0)
        self.assertEqual(s["duplicate_occurrences"], 0)
        self.assertEqual(s["max_repeat"], 0)


class ClassifyViolationTest(unittest.TestCase):
    def test_multi优先(self):
        self.assertEqual(aph.classify_rule_violation(
            {"qtype": "multi", "stem": "如图所示", "answer": "AB"}), "multi")

    def test_如图无图(self):
        self.assertEqual(aph.classify_rule_violation(
            {"qtype": "fill", "stem": "如图所示，求面积", "options": "[]",
             "answer": "12"}), "如图无图")
        # 选项里有图不算无图
        self.assertEqual(aph.classify_rule_violation(
            {"qtype": "choice", "stem": "如图所示", "options": '["【IMG:x.png】"]',
             "answer": "A"}), "其他")
        # 题干有图不算无图
        self.assertEqual(aph.classify_rule_violation(
            {"qtype": "fill", "stem": "如图【IMG:x.png】求面积", "options": "[]",
             "answer": "略"}), "占位答案")

    def test_占位答案(self):
        self.assertEqual(aph.classify_rule_violation(
            {"qtype": "solve", "stem": "计算下列各题", "options": "[]",
             "answer": "见解析"}), "占位答案")

    def test_其他(self):
        self.assertEqual(aph.classify_rule_violation(
            {"qtype": "fill", "stem": "典型例题：计算下列各式", "options": "[]",
             "answer": "5"}), "其他")


class ClassifyContentProblemTest(unittest.TestCase):
    def test_命名分类(self):
        cases = {
            "答案纯图片：【IMG:a.png】": "answer_image_only",
            "占位答案：略": "placeholder_answers",
            "填空题题干含 (1)(2) 多小问": "fill_multi_subpart",
            "填空题答案含 (1)(2) 多小问": "fill_multi_subpart",
            "解答题题干含填空线": "solve_blank_line",
            "单选题答案不是单个字母：AB": "choice_multi_letter",
            "多选题答案字母数量异常：ABCDEF": "choice_multi_letter",
            "题干混入页脚：第1页 共2页": "other_defects",
            "答案为空": "other_defects",
            "题型异常：other": "other_defects",
        }
        for msg, cat in cases.items():
            self.assertEqual(aph.classify_content_problem(msg), cat, msg)

    def test_缺陷明细归一(self):
        self.assertEqual(aph.problem_kind("答案纯图片：【IMG:a.png】"), "答案纯图片")
        self.assertEqual(aph.problem_kind("单选题答案不是单个字母：AB"), "选择题答案不是单字母")
        self.assertEqual(aph.problem_kind("第 B 个选项尾部混入页码：3 页"),
                         "选项尾部混入页码")
        self.assertEqual(aph.problem_kind("填空题题干含 (1)(2) 多小问"),
                         "填空题题干含 (1)(2) 多小问")


# ---------------------------------------------------------------------------
# 临时 sqlite 小库端到端测试
# ---------------------------------------------------------------------------

SCHEMA = """
CREATE TABLE resources(
    id INTEGER PRIMARY KEY, name TEXT, subject TEXT, stage TEXT, grade TEXT,
    dup_of TEXT, internal_only INTEGER DEFAULT 0, quality INTEGER);
CREATE TABLE questions(
    id INTEGER PRIMARY KEY, resource_id INTEGER, seq INTEGER, qtype TEXT,
    stem TEXT, options TEXT, answer TEXT, analysis TEXT, points TEXT,
    score REAL, difficulty TEXT, images TEXT, has_answer INTEGER DEFAULT 0,
    opts_bad INTEGER DEFAULT 0, cond_bad INTEGER DEFAULT 0, cond_reason TEXT,
    pickable INTEGER DEFAULT 0, kp TEXT, txt_bad INTEGER DEFAULT 0,
    txt_reason TEXT, sub TEXT, src_seq INTEGER, diff_score REAL,
    diff_star INTEGER, is_final INTEGER DEFAULT 0);
CREATE TABLE manual_block(qid INTEGER PRIMARY KEY, reason TEXT, ts TEXT);
CREATE TABLE pool_block(
    rid INTEGER, level INTEGER, reason TEXT, added TEXT, note TEXT,
    active INTEGER DEFAULT 1);
CREATE TABLE quality_flags(
    qid INTEGER, rid INTEGER, flag TEXT, sev INTEGER, detail TEXT,
    detected_at TEXT, source TEXT, active INTEGER DEFAULT 1,
    PRIMARY KEY(qid, flag));
CREATE TABLE question_quality(qid INTEGER PRIMARY KEY, rid INTEGER, score INTEGER);
CREATE TABLE settings(key TEXT PRIMARY KEY, value TEXT);
CREATE TABLE paper_drafts(
    id INTEGER PRIMARY KEY, user_id INTEGER, title TEXT, grade TEXT,
    subject TEXT, config TEXT, question_ids TEXT, created_at TEXT);
CREATE TABLE exams(
    id INTEGER PRIMARY KEY, user_id INTEGER, kind TEXT, resource_id INTEGER,
    title TEXT, stage TEXT, grade TEXT, subject TEXT, topics TEXT,
    question_ids TEXT, total_score REAL, duration INTEGER, created_at TEXT,
    submitted_at TEXT, score REAL, auto_score REAL, pending_score REAL,
    status TEXT, up_over INTEGER);
CREATE TABLE make_batches(
    id INTEGER PRIMARY KEY, code_id INTEGER, code TEXT, grade TEXT,
    term TEXT, subject TEXT, edition TEXT, plan TEXT, npapers INTEGER,
    created_at TEXT, ip TEXT, user_id INTEGER);
CREATE TABLE make_papers(
    id INTEGER PRIMARY KEY, batch_id INTEGER, seq INTEGER, title TEXT,
    kind TEXT, unit TEXT, difficulty TEXT, question_ids TEXT,
    total_score REAL, nq INTEGER, note TEXT);
"""


def make_audit_db(empty=False):
    """建临时小库，返回 (path, conn)。行号与注释对应真实缺陷类型。"""
    d = tempfile.mkdtemp(prefix="audit-test-")
    path = os.path.join(d, "mini.db")
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.executescript(SCHEMA)
    if empty:
        conn.commit()
        return path, conn

    conn.executemany(
        "INSERT INTO resources(id,name,subject,stage,dup_of,internal_only) "
        "VALUES(?,?,?,?,?,?)",
        [
            (1, "r1", "数学", "初中", None, 0),
            (2, "r2", "数学", "高中", None, 0),
            (3, "r3", "数学", "初中", "1", 0),
            (4, "r4", "数学", "初中", None, 1),
            (5, "r5", "数学", "初中", None, 0),
        ])

    def q(qid, rid, qtype, stem, answer, options="[]", has_answer=1, pickable=1):
        return (qid, rid, 1, qtype, stem, options, answer, "", "",
                2.0, "中", "[]", has_answer, 0, 0, None, pickable,
                "", 0, None, None, qid, None, None, 0)

    rows = [
        # 违规：如图无图 + 内容缺陷
        q(1, 1, "fill", "如图所示，计算图形的面积", "12"),
        # 违规：占位答案 + 内容缺陷
        q(2, 1, "solve", "计算下列各题并写出过程，注意步骤", "见解析"),
        # 违规：multi（多选空答案）+ 答案为空
        q(3, 1, "multi", "下列说法正确的是", "", '["A. 1","B. 2"]'),
        # 违规：其他（讲义话术），无内容缺陷
        q(4, 1, "fill", "典型例题：计算下列各式", "5"),
        # 高中卷：不在池，但仍在 pickable=1 违规统计里
        q(5, 2, "fill", "如图所示，计算图形的面积", "12"),
        # 填空多小问
        q(6, 1, "fill", "观察下图并填空：（1）____（2）____", "10"),
        # 解答题带填空线
        q(7, 1, "solve", "已知 a=b，求证 c=d，并在横线处填空 ___", "1"),
        # 选择题多字母
        q(8, 1, "choice", "下列说法中正确的是（ ）", "AB",
          '["A. 1","B. 2","C. 3","D. 4"]'),
        # 其他明显缺陷：题干混入分卷标题
        q(9, 1, "choice", "一、选择题\n下列各数中最小的是（ ）", "A",
          '["A. 1","B. 2","C. 3","D. 4"]'),
        # 答案纯图
        q(10, 1, "fill", "看图填空，写出答案", "【IMG:p1.png】"),
        # 另一条占位答案
        q(11, 1, "solve", "计算下列各题并写出过程", "略"),
        # 答案为空（解答题，pick_rules 不拦，但属于其他明显缺陷）
        q(12, 1, "solve", "计算下列各题并写出过程", ""),
        # 干净池题
        q(13, 1, "fill", "计算 12+8 的值", "20"),
        # 干净池题，但带 active sev2 旗标
        q(14, 1, "fill", "化简下列代数式并求值", "3x"),
        # 重复卷 / 内部卷 / pool_block / manual_block / pickable=0 / qscore<60
        q(15, 3, "fill", "计算 3+4 的值", "7"),
        q(16, 4, "fill", "计算 3+4 的值", "7"),
        q(17, 5, "fill", "计算 3+4 的值", "7"),
        q(18, 1, "fill", "计算 3+4 的值", "7"),
        q(19, 1, "fill", "计算 3+4 的值", "7", pickable=0),
        q(20, 1, "fill", "计算 3+4 的值", "7"),
    ]
    conn.executemany(
        "INSERT INTO questions(id,resource_id,seq,qtype,stem,options,answer,"
        "analysis,points,score,difficulty,images,has_answer,opts_bad,cond_bad,"
        "cond_reason,pickable,kp,txt_bad,txt_reason,sub,src_seq,diff_score,"
        "diff_star,is_final) VALUES(" + ",".join(["?"] * 25) + ")", rows)
    conn.execute("INSERT INTO manual_block(qid,reason,ts) VALUES(18,'人工','t')")
    conn.execute("INSERT INTO pool_block(rid,level,reason,active) VALUES(5,1,'坏卷',1)")
    conn.execute(
        "INSERT INTO quality_flags(qid,rid,flag,sev,active) VALUES(14,1,'stem_long',2,1)")
    conn.execute("INSERT INTO question_quality(qid,rid,score) VALUES(20,1,50)")
    conn.execute("INSERT INTO settings(key,value) VALUES('pool_stages','小学,初中')")
    conn.execute("INSERT INTO settings(key,value) VALUES('qscore_gate','1')")

    # 失效题号：paper_drafts / exams / make_papers
    conn.execute(
        "INSERT INTO paper_drafts(id,user_id,title,question_ids,created_at) "
        "VALUES(1,1,'d1',?, 't')", (json.dumps([1, 999999, 19]),))
    conn.execute(
        "INSERT INTO paper_drafts(id,user_id,title,question_ids,created_at) "
        "VALUES(2,1,'d2',?, 't')", (json.dumps([13]),))
    conn.execute(
        "INSERT INTO exams(id,user_id,kind,title,question_ids,created_at) "
        "VALUES(1,1,'paper','e1',?, 't')", (json.dumps([2, 888888]),))

    conn.executemany(
        "INSERT INTO make_batches(id,code,grade,term,subject,edition,npapers) "
        "VALUES(?,?,?,?,?,?,?)",
        [(1, "C1", "七年级", "上册", "数学", "北师大版", 2),
         (2, "C2", "七年级", "上册", "数学", "北师大版", 2)])
    conn.executemany(
        "INSERT INTO make_papers(id,batch_id,seq,title,question_ids) "
        "VALUES(?,?,?,?,?)",
        [
            (1, 1, 1, "p1", json.dumps([1, 2])),
            (2, 1, 2, "p2", json.dumps([19])),
            (3, 2, 1, "p3", json.dumps([1, 2])),
            (4, 2, 2, "p4", json.dumps([2, 3])),
        ])
    conn.commit()
    return path, conn


class MiniDbAuditTest(unittest.TestCase):
    def setUp(self):
        self.path, self.conn = make_audit_db()
        self.conn.close()

    def tearDown(self):
        try:
            os.remove(self.path)
            os.rmdir(os.path.dirname(self.path))
        except OSError:
            pass

    def test_端到端只读审计(self):
        report = aph.run_audit(self.path, sample=2)
        self.assertEqual(report["totals"]["questions"], 20)
        self.assertEqual(report["totals"]["pickable_1"], 19)

        # 1) pickable=1 违规分类：互斥且求和等于总数
        viol = report["pickable_violations"]
        self.assertEqual(sum(viol["categories"].values()), viol["total"])
        self.assertEqual(viol["categories"]["multi"], 1)       # q3
        self.assertGreaterEqual(viol["categories"]["如图无图"], 2)  # q1,q5
        self.assertGreaterEqual(viol["categories"]["占位答案"], 2)  # q2,q11
        self.assertGreaterEqual(viol["categories"]["其他"], 1)     # q4 等

        # 2) 可组卷池：排除高中/重复/内部/pool_block/manual_block/低质量
        pool = report["eligible_pool"]
        self.assertEqual(pool["count"], 13)
        self.assertEqual(sum(pool["rule_violation_categories"].values()),
                         pool["rule_violations"])
        self.assertGreaterEqual(pool["rule_violations"], 4)
        self.assertEqual(pool["active_sev2_flags"], 1)  # q14
        self.assertGreaterEqual(pool["answer_image_only"], 1)   # q10
        self.assertGreaterEqual(pool["placeholder_answers"], 1)  # q2/q11
        self.assertGreaterEqual(pool["fill_multi_subpart"], 1)   # q6
        self.assertGreaterEqual(pool["solve_blank_line"], 1)     # q7
        self.assertGreaterEqual(pool["choice_multi_letter"], 1)  # q8
        self.assertGreaterEqual(pool["other_defects"], 1)        # q3/q9/q12
        self.assertGreaterEqual(pool["any_content_defects"], 1)

        # 3) 失效题号
        pd = report["stale"]["paper_drafts"]
        self.assertEqual(pd["refs_total"], 4)
        self.assertEqual(pd["refs_missing"], 1)
        self.assertEqual(pd["refs_pickable_zero"], 1)
        self.assertEqual(pd["refs_invalid"], 2)
        self.assertEqual(pd["rows_with_invalid"], 1)
        ex = report["stale"]["exams"]
        self.assertEqual(ex["refs_missing"], 1)
        self.assertEqual(ex["refs_invalid"], 1)
        mp = report["stale"]["make_papers"]
        self.assertEqual(mp["refs_total"], 7)
        self.assertEqual(mp["refs_pickable_zero"], 1)
        self.assertEqual(mp["refs_invalid"], 1)
        mb = report["stale"]["make_batches"]
        self.assertEqual(mb["batches_count"], 2)
        self.assertEqual(mb["within_batch_duplicate_occurrences"], 1)
        self.assertEqual(mb["batches"][1]["refs"], 4)
        self.assertEqual(mb["batches"][1]["unique_refs"], 3)

        # 样例与闸门
        self.assertIn("samples", report)
        self.assertTrue(report["samples"]["pickable_violations"]["如图无图"])
        self.assertGreater(report["samples"]["eligible_pool_defects"]["answer_image_only"][0]["id"], 0)
        gate = aph.build_gate(report, fail_on_defects=True)
        self.assertEqual(gate["exit_code"], 1)
        self.assertTrue(gate["has_defects"])

    def test_只读连接不会写入(self):
        before = os.stat(self.path).st_mtime_ns
        report = aph.run_audit(self.path, sample=0)
        after = os.stat(self.path).st_mtime_ns
        self.assertEqual(before, after)
        self.assertEqual(report["meta"]["db_path"], os.path.abspath(self.path))


class CliTest(unittest.TestCase):
    def setUp(self):
        self.paths = []

    def tearDown(self):
        for p in self.paths:
            try:
                os.remove(p)
            except OSError:
                pass

    def _tmp(self, name):
        d = tempfile.mkdtemp(prefix="audit-cli-")
        self.paths.append(d)
        return os.path.join(d, name)

    def test_干净空库_fail_on_defects返回0(self):
        path, conn = make_audit_db(empty=True)
        conn.close()
        self.paths.append(path)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = aph.main(["--db", path, "--json", "--fail-on-defects"])
        self.assertEqual(code, 0)
        report = json.loads(buf.getvalue())
        self.assertEqual(report["eligible_pool"]["count"], 0)
        self.assertFalse(report["gate"]["has_defects"])

    def test_有缺陷库输出文件与对比(self):
        path, conn = make_audit_db()
        conn.close()
        self.paths.append(path)
        out_json = self._tmp("baseline.json")
        out_md = self._tmp("summary.md")

        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = aph.main(["--db", path, "--json", "--sample", "1",
                             "--out", out_json, "--fail-on-defects"])
        self.assertEqual(code, 1)
        with open(out_json, "r", encoding="utf-8") as f:
            baseline = json.load(f)
        self.assertEqual(baseline["tool"], "audit_pool_health")
        self.assertEqual(baseline["gate"]["exit_code"], 1)
        self.assertIn("samples", baseline)

        # 通过 --compare 与基线对比（同一状态，delta 应为 0）
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = aph.main(["--db", path, "--json", "--compare", out_json])
        self.assertEqual(code, 0)
        cmp_report = json.loads(buf.getvalue())
        self.assertEqual(cmp_report["compare"]["regressed"], [])
        self.assertIn("eligible_pool.count", cmp_report["compare"]["unchanged"])

        # Markdown 摘要输出
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = aph.main(["--db", path, "--out", out_md])
        self.assertEqual(code, 0)
        with open(out_md, "r", encoding="utf-8") as f:
            md = f.read()
        self.assertIn("题库组卷池健康审计", md)
        self.assertIn("可组卷池内缺陷", md)


if __name__ == "__main__":
    unittest.main()
