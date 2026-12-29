# -*- coding: utf-8 -*-
import sqlite3, json, os
DB=r"E:\jin\netclass\data\app.db"
c=sqlite3.connect(DB); c.row_factory=sqlite3.Row
c.execute("PRAGMA busy_timeout=900000")
tot=c.execute("select count(*) n from questions").fetchone()["n"]
bad=c.execute("select count(*) n from questions where coalesce(opts_bad,0)=1").fetchone()["n"]
pool=c.execute("""select count(*) n from questions q join resources r on r.id=q.resource_id
 where q.has_answer=1 and q.pickable=1 and q.is_final=1 and r.dup_of is null and coalesce(q.opts_bad,0)=0""").fetchone()["n"]
print("total",tot,"opts_bad",bad,"pool",pool)
for i in (1293744,1955370,1288704):
    row=c.execute("select id,qtype,stem,answer,options,images from questions where id=?",(i,)).fetchone()
    if not row: print(i,"MISSING"); continue
    print("="*60); print(i,row["qtype"])
    print("stem:",(row["stem"] or "")[:120])
    print("ans:",(row["answer"] or "")[:60])
    try:
        o=json.loads(row["options"] or "[]"); print("opts:",o)
    except Exception as e: print("opts raw:",(row["options"] or "")[:80])
    im=json.loads(row["images"] or "[]"); print("imgs:",len(im))
