# -*- coding: utf-8 -*-
import sqlite3, os
os.chdir(r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900000); c.row_factory=sqlite3.Row
fixed=[r['id'] for r in c.execute("SELECT DISTINCT id FROM _p07_bak WHERE field IN ('options','analysis')")]
for qid in fixed:
    fields=[r['field'] for r in c.execute("SELECT field FROM _p07_bak WHERE id=? ORDER BY field",(qid,))]
    cur=c.execute("SELECT opts_bad,txt_reason,pickable FROM questions WHERE id=?",(qid,)).fetchone()
    print(qid,"bak字段:",fields,"| 当前 bad",cur['opts_bad'],"pk",cur['pickable'])
c.close()
