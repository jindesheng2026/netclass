# -*- coding: utf-8 -*-
"""答题卡卷残题核查：多少个 qid 落在关联表里"""
import sqlite3, sys
sys.stdout.reconfigure(encoding="utf-8")
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
qids = [r[0] for r in c.execute("SELECT q.id FROM resources r JOIN questions q ON q.resource_id=r.id WHERE r.parse_status='notpaper'")]
print("qids:", len(qids))
qs = ",".join("?" * len(qids))
for t, col in (("answers", "question_id"), ("question_fp", "qid"), ("manual_block", "qid"), ("question_clean_archive", "question_id")):
    n = c.execute("SELECT COUNT(*) FROM %s WHERE %s IN (%s)" % (t, col, qs), qids).fetchone()[0]
    print(" ", t, n)
print("这72题的 has_answer 分布:", c.execute("SELECT has_answer, COUNT(*) FROM questions WHERE id IN (%s) GROUP BY 1" % qs, qids).fetchall())
