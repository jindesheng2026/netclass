# -*- coding: utf-8 -*-
"""清 q_review_log 历史孤儿（qid 已不存在），复核全关联表孤儿。"""
import sqlite3
con = sqlite3.connect("E:/jin/netclass/data/app.db", timeout=120)
con.execute("PRAGMA busy_timeout=300000")
REL = {"quality_flags": "qid", "q_review_log": "qid", "qc_baseline": "qid", "question_fp": "qid",
       "manual_block": "qid", "q_issue_tags": "qid", "q_report": "qid",
       "question_clean_archive": "question_id", "golden_truth": "qid", "answers": "question_id"}

n = con.execute("""DELETE FROM q_review_log WHERE NOT EXISTS
    (SELECT 1 FROM questions q WHERE q.id=q_review_log.qid)""").rowcount
con.commit()
print("清 q_review_log 孤儿", n)

for t, col in REL.items():
    dang = con.execute(f"SELECT count(*) FROM {t} WHERE NOT EXISTS "
                       f"(SELECT 1 FROM questions q WHERE q.id={t}.{col})").fetchone()[0]
    print(f"  孤儿 {t}: {dang}")

q1 = lambda s: con.execute(s).fetchone()[0]
print("总题", q1("SELECT count(*) FROM questions"),
      "| 在池", q1("SELECT count(*) FROM questions WHERE pickable=1"),
      "| 池外", q1("SELECT count(*) FROM questions WHERE pickable=0"),
      "| active flag", q1("SELECT count(*) FROM quality_flags WHERE active=1"))
con.close()
