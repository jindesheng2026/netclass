# -*- coding: utf-8 -*-
import sqlite3, os, re, sys
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
for flag in ["answer_relic_roll","answer_lead_shell"]:
    n=con.execute("""SELECT COUNT(*) c FROM quality_flags f JOIN questions q ON q.id=f.qid
    WHERE f.flag=? AND f.active=1 AND q.pickable=1""",(flag,)).fetchone()["c"]
    print(flag,n)
print("\n--- answer_lead_shell 抽样 ---")
rows=con.execute("""SELECT q.id,q.resource_id,q.qtype,q.stem,q.answer FROM quality_flags f
JOIN questions q ON q.id=f.qid WHERE f.flag='answer_lead_shell' AND f.active=1 AND q.pickable=1
ORDER BY q.id LIMIT 20""").fetchall()
for r in rows:
    a=(r["answer"] or "")
    print("#%d [%s] ans=%s S=%s"%(r["id"],r["qtype"],repr(a[:40]), (r["stem"] or "")[:35].replace("\n"," ")))
con.close()
