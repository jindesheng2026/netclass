# -*- coding: utf-8 -*-
import sqlite3, sys, os
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT); os.chdir(ROOT)
import pick_rules
DB=os.path.join(ROOT,"data","app.db")
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row; cur=con.cursor()
i="1247533"
cond=pick_rules.cond("q","r.subject")
parts=[p.strip() for p in cond.split(" AND ")]
r=cur.execute("""SELECT q.*,r.subject rsub,r.internal_only,r.dup_of,r.category
  FROM questions q JOIN resources r ON r.id=q.resource_id WHERE q.id=?""",(i,)).fetchone()
print("dup_of 原始=",repr(r["dup_of"])," internal=",r["internal_only"])
for k,p in enumerate(parts):
    try:
        v=cur.execute("SELECT (CASE WHEN (%s) THEN 1 ELSE 0 END) ok FROM questions q JOIN resources r ON r.id=q.resource_id WHERE q.id=?"%p,(i,)).fetchone()["ok"]
    except Exception as e:
        v="ERR:%s"%e
    if v!=1:
        print(f"[挡 {k}] {p}  -> {v}")
con.close()
