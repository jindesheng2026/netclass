# -*- coding: utf-8 -*-
import sqlite3, sys, io
sys.stdout=io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
con=sqlite3.connect(r"E:\jin\netclass\data\app.db"); con.row_factory=sqlite3.Row
cur=con.cursor()
for rid_id in (1924192,1896569):
    r=cur.execute("""SELECT q.id,q.resource_id,q.seq,q.qtype,q.stem,q.options,q.answer,q.analysis,
    q.points,q.has_answer,q.opts_bad,q.pickable,q.kp,q.is_final,q.images,
    r.path,r.name,r.ext FROM questions q LEFT JOIN resources r ON q.resource_id=r.id WHERE q.id=?""",(rid_id,)).fetchone()
    if not r: print("NOT FOUND",rid_id); continue
    print("\n########## #%s ##########"%rid_id)
    for k in r.keys(): print(f"=== {k} ==="); print(r[k])
print("\n--- 1896569 同卷邻近 ---")
r=cur.execute("SELECT resource_id FROM questions WHERE id=1896569").fetchone()
if r:
    for x in cur.execute("SELECT id,seq,qtype,substr(stem,1,80) st,answer FROM questions WHERE resource_id=? ORDER BY seq",(r['resource_id'],)):
        print(x['id'],x['seq'],x['qtype'],"ans=",x['answer'],"|",(x['st'] or '')[:70])
con.close()
