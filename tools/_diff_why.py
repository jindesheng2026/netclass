# -*- coding: utf-8 -*-
import sqlite3, os
os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
rows = c.execute("""SELECT q.id, q.resource_id rid, b.diff_score o, q.diff_score n, q.seq, q.src_seq,
                           (SELECT question_count FROM resources WHERE id=q.resource_id) qc,
                           (SELECT COUNT(*) FROM questions x WHERE x.resource_id=q.resource_id) realn
                    FROM _diff_bak b JOIN questions q ON q.id=b.id
                    WHERE b.diff_score IS NOT NULL AND (b.diff_score-q.diff_score)>=10 LIMIT 8""").fetchall()
for r in rows:
    print("#%d rid%d %s→%.1f  seq=%s src_seq=%s  question_count=%s 真实题数=%d" %
          (r["id"], r["rid"], r["o"], r["n"], r["seq"], r["src_seq"], r["qc"], r["realn"]))
n = c.execute("""SELECT COUNT(*) FROM resources r WHERE r.question_count IS NOT NULL AND r.question_count <> (
                 SELECT COUNT(*) FROM questions q WHERE q.resource_id=r.id)""").fetchone()[0]
print("question_count 与实际题数不一致的卷：%d" % n)
c.close()
