# -*- coding: utf-8 -*-
import sqlite3, sys, io
sys.stdout=io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
con=sqlite3.connect(r"E:\jin\netclass\data\app.db"); con.row_factory=sqlite3.Row
cur=con.cursor()
for rid_id in (1893279,):
    r=cur.execute("""SELECT q.id,q.resource_id,q.seq,q.qtype,q.stem,q.options,q.answer,q.analysis,
    q.points,q.has_answer,q.opts_bad,q.cond_bad,q.pickable,q.kp,q.txt_bad,q.txt_reason,q.is_final,q.images,
    r.path,r.name,r.ext,r.parse_msg FROM questions q LEFT JOIN resources r ON q.resource_id=r.id WHERE q.id=?""",(rid_id,)).fetchone()
    if not r: print("NOT FOUND",rid_id); con.close(); sys.exit()
    for k in r.keys(): print(f"=== {k} ==="); print(r[k])
    print("\n--- 同卷邻近 ---")
    for x in cur.execute("SELECT id,seq,qtype,substr(stem,1,90) st,has_answer,pickable FROM questions WHERE resource_id=? ORDER BY seq",(r['resource_id'],)):
        print(x['id'], x['seq'], x['qtype'],"ha=",x['has_answer'],"pk=",x['pickable'],"|",(x['st'] or '')[:80])
con.close()
