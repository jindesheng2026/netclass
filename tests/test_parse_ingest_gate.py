# -*- coding: utf-8 -*-
"""解析入库闸门的端到端测试面（2026-12-29 P1）。

不碰 data\\app.db：用临时 SQLite 库替换 db.connect，直接跑 ingest.save_questions，
验证 Q37–Q43 七类新规则在入库当场落 active sev=1 flag 并把 pickable 置 0；
干净题保持 pickable=1（不误杀）。

跑法：python -m unittest discover -s tests -v
"""
import json
import os
import shutil
import sqlite3
import sys
import tempfile
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import db as dbm  # noqa: E402
import ingest  # noqa: E402


SCHEMA = """
CREATE TABLE resources(
    id INTEGER PRIMARY KEY, path TEXT, name TEXT, ext TEXT, stage TEXT, grade TEXT,
    subject TEXT, category TEXT, unit TEXT, is_exam INTEGER DEFAULT 1,
    parse_status TEXT DEFAULT 'pending', question_count INTEGER DEFAULT 0,
    answer_count INTEGER DEFAULT 0, parse_msg TEXT, quality INTEGER DEFAULT 0,
    dup_of INTEGER, internal_only INTEGER DEFAULT 0, parser_ver TEXT);
CREATE TABLE questions(
    id INTEGER PRIMARY KEY AUTOINCREMENT, resource_id INTEGER, seq INTEGER, src_seq INTEGER,
    qtype TEXT, stem TEXT, options TEXT, answer TEXT, analysis TEXT, points TEXT,
    score REAL DEFAULT 2, difficulty TEXT DEFAULT '中', images TEXT,
    has_answer INTEGER DEFAULT 0, pickable INTEGER DEFAULT 1,
    opts_bad INTEGER DEFAULT 0, cond_bad INTEGER DEFAULT 0, txt_bad INTEGER DEFAULT 0,
    txt_reason TEXT, sub TEXT, diff_score REAL, diff_star INTEGER, is_final INTEGER DEFAULT 0);
CREATE TABLE settings(key TEXT PRIMARY KEY, value TEXT);
CREATE TABLE question_fp(fp TEXT NOT NULL, qid INTEGER NOT NULL, PRIMARY KEY(fp, qid));
CREATE TABLE manual_block(qid INTEGER PRIMARY KEY);
CREATE TABLE pool_block(
    rid INTEGER, level TEXT, reason TEXT, added TEXT, active INTEGER DEFAULT 1, note TEXT);
CREATE TABLE question_quality(qid INTEGER PRIMARY KEY, score INTEGER);
CREATE TABLE ingest_pending(
    rid INTEGER PRIMARY KEY, name TEXT, subject TEXT, stage TEXT, grade TEXT, category TEXT,
    nq INTEGER, n_dup INTEGER, dup_detail TEXT, payload TEXT, parse_status TEXT,
    parse_msg TEXT, quality INTEGER, difficulty TEXT, status TEXT, created_at TEXT,
    decided_at TEXT);
"""


def _q(seq, qtype, stem, answer, options=None):
    return {
        "seq": seq, "_num": seq, "qtype": qtype, "stem": stem,
        "options": options if options is not None else [],
        "answer": answer, "analysis": "", "points": [], "score": 5,
        "images": [], "has_answer": 1 if str(answer or "").strip() else 0,
    }


def _temp_db():
    tmpdir = tempfile.mkdtemp(prefix="netclass-ingest-")
    path = os.path.join(tmpdir, "t.db")
    conn = sqlite3.connect(path)
    conn.executescript(SCHEMA)
    conn.execute(
        "INSERT INTO resources(id,path,name,ext,stage,grade,subject,category,unit,"
        "is_exam,parse_status) VALUES(1,?,?,?,?,?,?,?,?,1,'pending')",
        (os.path.join(tmpdir, "卷1.docx"), "七年级数学测试卷", ".docx",
         "初中", "七年级", "数学", "同步", ""))
    conn.execute("INSERT INTO settings(key,value) VALUES('pool_stages','小学,初中')")
    conn.commit()
    conn.close()
    return tmpdir, path


class ParseIngestGateTest(unittest.TestCase):
    def setUp(self):
        self.tmpdir, self.path = _temp_db()
        self.orig_connect = dbm.connect
        self.orig_diff = ingest.DIFF_DIR
        ingest.DIFF_DIR = os.path.join(self.tmpdir, "diff")

        def _connect(path=None):
            return self.orig_connect(self.path)

        self.patcher = mock.patch.object(dbm, "connect", _connect)
        self.patcher.start()

    def tearDown(self):
        self.patcher.stop()
        ingest.DIFF_DIR = self.orig_diff
        shutil.rmtree(self.tmpdir, ignore_errors=True)

    def _read(self):
        conn = sqlite3.connect(self.path)
        conn.row_factory = sqlite3.Row
        try:
            flags = {}
            for r in conn.execute(
                    "SELECT qid, flag, sev, active, detail FROM quality_flags"):
                flags.setdefault(r["qid"], {})[r["flag"]] = dict(r)
            pick = {r["id"]: r["pickable"] for r in conn.execute(
                "SELECT id, pickable FROM questions")}
            seqs = {r["id"]: r["seq"] for r in conn.execute(
                "SELECT id, seq FROM questions")}
            return flags, pick, seqs
        finally:
            conn.close()

    def test_入库当场对七类缺陷落active阻断标记(self):
        choice_opts = ["A. -3", "B. 0", "C. 1", "D. 2"]
        qs = [
            # 1 干净选择题：不得误杀
            _q(1, "choice", "下列各数中，最小的数是（　）", "A", choice_opts),
            # 2 / 16 答案纯图片
            _q(2, "fill", "把下面的分数化成小数，填在横线上。", "【IMG:p1.png】"),
            _q(16, "choice", "下列图形中，面积最大的是（　）", "【IMG:a.png】", ["A. 甲", "B. 乙"]),
            # 3 / 20 占位答案
            _q(3, "fill", "把一个圆平均分成四份，每份是多少？", "见详解"),
            _q(20, "fill", "一个数的平方等于 9，这个数是多少？", "略"),
            # 4 / 15 选择题/判断题答案异常
            _q(4, "choice", "下列各数中，最大的数是（　）", "ACD", choice_opts),
            _q(15, "judge", "所有的偶数都是合数。", "可能"),
            # 5 / 6 填空题多小问（题干 / 答案）
            _q(5, "fill", "计算下面各题：\n（1）3+2\n（2）4+5", "5；9"),
            _q(6, "fill", "计算下面各题，把结果填在横线上：", "（1）5；（2）9"),
            # 7 / 8 解答题带填空线（下划线 / 括号填空）
            _q(7, "solve", "已知 x＝2，则 x² 的值为 ______．", "4"),
            _q(8, "solve", "解方程并填空：x+1=（　）", "3"),
            # 9 / 10 / 11 页码、页脚、试卷头混入
            _q(9, "choice", "若关于 x 的不等式组无解，则满 0 − − 第 ≤ 25 页 不等式与不等式组·4 足条件的是（）",
               "A", choice_opts),
            _q(10, "choice", "已知 x 的值，求代数式的值，注意运算顺序。 第 3 页，共 24 页",
               "A", choice_opts),
            _q(11, "choice", "绝密★启用前 2024年数学试卷 下列各数中最小的是（　）",
               "A", choice_opts),
            # 12 / 13 / 14 下一题 / 分卷 / 答案段头
            _q(12, "solve", "求下列各题的值，写出过程。\n5．求 x 的值", "3"),
            _q(13, "solve", "求下列各题的值，写出过程。\n第Ⅱ卷 二、填空题", "3"),
            _q(14, "solve", "求下列各题的值，写出过程。\n答案：A", "3"),
            # 17 答案图文混合 / 18 合法填空 / 19 合法多选：不得误杀
            _q(17, "solve", "解方程：x+1=2，写出解答过程。", "x=1 【IMG:p1.png】"),
            _q(18, "fill", "分式方程 (x+m)/(x−2)=3 有增根，则 m=____", "-1"),
            _q(19, "multi", "下列说法正确的有（　）", "AB、D",
               ["A. 甲", "B. 乙", "C. 丙", "D. 丁"]),
        ]
        res = ingest.save_questions(1, qs, "parsed", "单测", quality=100, difficulty="中")
        self.assertIn(res, ("parsed", None))  # 正常入库返回 None
        flags, pick, seqs = self._read()
        by_seq = {}
        for qid, seq in seqs.items():
            by_seq[seq] = (qid, flags.get(qid, {}), pick.get(qid))

        expect = {
            2: "ans_img_only", 16: "ans_img_only",
            3: "ans_placeholder", 20: "ans_placeholder",
            4: "choice_ans_bad", 15: "choice_ans_bad",
            5: "fill_subparts", 6: "fill_subparts",
            7: "solve_blank", 8: "solve_blank",
            9: "page_leak", 10: "page_leak", 11: "page_leak",
            12: "split_or_next_q", 13: "split_or_next_q", 14: "split_or_next_q",
        }
        for seq, flag in expect.items():
            qid, qf, pk = by_seq[seq]
            self.assertIn(flag, qf, "seq=%d 缺 %s，实际 %s" % (seq, flag, sorted(qf)))
            hit = qf[flag]
            self.assertEqual(hit["sev"], 1, "seq=%d %s 应 sev=1" % (seq, flag))
            self.assertEqual(hit["active"], 1, "seq=%d %s 应 active=1" % (seq, flag))
            self.assertEqual(pk, 0, "seq=%d 应出池 pickable=0" % seq)
        for seq in (1, 17, 18, 19):
            qid, qf, pk = by_seq[seq]
            self.assertEqual(pk, 1, "干净题 seq=%d 被误杀：%s" % (seq, sorted(qf)))

    def test_quality_gate转发壳同样生效(self):
        import quality_gate as qg
        qs = [
            _q(1, "choice", "下列各数中，最小的数是（　）", "A",
               ["A. -3", "B. 0", "C. 1", "D. 2"]),
            _q(2, "fill", "把下面的分数化成小数，填在横线上。", "【IMG:p1.png】"),
        ]
        ingest.save_questions(1, qs, "parsed", "单测", quality=100, difficulty="中")
        flags, pick, seqs = self._read()
        by_seq = {seq: (qid, pick.get(qid)) for qid, seq in seqs.items()}
        qid2, pk2 = by_seq[2]
        self.assertEqual(pk2, 0)
        self.assertIn("ans_img_only", flags[qid2])
        # 转发壳的 check_q 也能看到新规则
        rec = qg.check_q({
            "id": 1, "resource_id": 1, "seq": 1, "qtype": "choice",
            "stem": "下列各数中，最小的数是（　）",
            "options": json.dumps(["A. -3", "B. 0"], ensure_ascii=False),
            "answer": "ACD", "analysis": "", "_subject": "数学",
        })
        self.assertIn("choice_ans_bad", {c for c, _s, _d in rec})


if __name__ == "__main__":
    unittest.main(verbosity=2)
