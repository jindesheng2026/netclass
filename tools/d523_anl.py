# -*- coding: utf-8 -*-
import sqlite3, os, re, sys
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("""SELECT q.id,q.resource_id,q.qtype,q.stem,q.answer,q.analysis FROM quality_flags f
JOIN questions q ON q.id=f.qid WHERE f.flag='analysis_shell' AND f.active=1 AND q.pickable=1
ORDER BY q.id LIMIT 30""").fetchall()
for r in rows:
    a=r["analysis"] or ""
    print("#%d [%s] ans=%d 解析=%s"%(r["id"],r["qtype"],len(r["answer"] or ""),repr(a[:45])))
con.close()
