# -*- coding: utf-8 -*-
import sqlite3, os, json
os.chdir(r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900000); c.row_factory=sqlite3.Row
fixed=[r['id'] for r in c.execute("SELECT DISTINCT id FROM _p07_bak WHERE field IN ('options','analysis')")]
print("已修字段题:",fixed)
for qid in fixed:
    r=c.execute("SELECT id,opts_bad,txt_reason,pickable,is_final,answer,options FROM questions WHERE id=?",(qid,)).fetchone()
    print(qid,"bad",r['opts_bad'],"pk",r['pickable'],"fin",r['is_final'],"ans",str(r['answer'])[:14],"| reason",str(r['txt_reason'])[:30])
# 首题
r=c.execute("SELECT id,opts_bad,txt_reason,pickable,is_final,answer FROM questions WHERE id=2184979").fetchone()
print("\n2184979:",dict(r) if r else "缺")
c.close()
