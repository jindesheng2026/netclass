# -*- coding: utf-8 -*-
"""从 _review_bak(D502IH) 重建被误清的 q_review_log purge 留痕 452 条（预期留存）。"""
import sqlite3
con = sqlite3.connect("E:/jin/netclass/data/app.db", timeout=120)
con.execute("PRAGMA busy_timeout=300000")

rows = con.execute("""SELECT qid,rid,code,note,uid,at FROM _review_bak WHERE code='D502IH'""").fetchall()
print("备份表 D502IH", len(rows))

# 防重：已存在的 (qid,code)
exist = {(r[0], r[1]) for r in con.execute("SELECT qid,code FROM q_review_log WHERE code='D502IH'")}
ins = 0
for qid, rid, code, note, uid, at in rows:
    if (qid, code) in exist: continue
    con.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at)
                   VALUES(?,?,?,?,?,?,?)""",
                (qid, rid, code, "purge", note, uid, at))
    ins += 1
con.commit()
print("重建留痕", ins)

# 复核
print("D502IH 现有", con.execute("SELECT count(*) FROM q_review_log WHERE code='D502IH'").fetchone()[0])
# 预期：这 452 指向已删题，属预期留存；其余表孤儿应为 0
REL = {"quality_flags": "qid", "qc_baseline": "qid", "question_fp": "qid",
       "manual_block": "qid", "q_issue_tags": "qid", "q_report": "qid",
       "question_clean_archive": "question_id", "golden_truth": "qid", "answers": "question_id"}
for t, col in REL.items():
    dang = con.execute(f"SELECT count(*) FROM {t} WHERE NOT EXISTS "
                       f"(SELECT 1 FROM questions q WHERE q.id={t}.{col})").fetchone()[0]
    print(f"  孤儿 {t}: {dang}")
con.close()
