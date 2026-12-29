# -*- coding: utf-8 -*-
import sqlite3, sys
sys.path.insert(0, r"E:\jin\netclass")
DB=r"E:\jin\netclass\data\app.db"
c=sqlite3.connect(DB); c.row_factory=sqlite3.Row

rows=c.execute("select id,field,new from _r93_bak where ts=(select max(ts) from _r93_bak)").fetchall()
print("rows to apply:",len(rows))
by={}
for r in rows:
    by.setdefault(r["id"],{})[r["field"]]=r["new"]

for qid,fields in by.items():
    sets=[]; vals=[]
    for f,v in fields.items():
        if f=="has_answer":
            sets.append("has_answer=?"); vals.append(int(v))
        else:
            sets.append("%s=?"%f); vals.append(v)
    vals.append(qid)
    c.execute("update questions set %s where id=?"%",".join(sets),vals)
    print("updated #%d -> %s"%(qid,",".join(fields.keys())))

c.commit()

# 复核
print("\n--- verify ---")
for qid in by:
    r=c.execute("select id,qtype,stem,options,answer,analysis,images,has_answer from questions where id=?",(qid,)).fetchone()
    print("#%d ans=%s has=%s"%(r["id"],(r["answer"] or "")[:30].replace("\n"," "),r["has_answer"]))
