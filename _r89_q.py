# -*- coding: utf-8 -*-
import sqlite3, sys, io
sys.stdout=io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
con=sqlite3.connect(r"E:\jin\netclass\data\app.db"); con.row_factory=sqlite3.Row
cur=con.cursor()
rid_id=1749805
r=cur.execute("""SELECT q.id,q.resource_id,q.seq,q.qtype,q.stem,q.options,q.answer,q.analysis,
q.points,q.score,q.difficulty,q.images,q.has_answer,q.opts_bad,q.cond_bad,q.cond_reason,
q.pickable,q.kp,q.txt_bad,q.txt_reason,q.sub,q.src_seq,q.diff_score,q.diff_star,q.is_final,
r.path,r.name,r.ext,r.parse_status,r.parse_msg,r.parser_ver
FROM questions q LEFT JOIN resources r ON q.resource_id=r.id
WHERE q.id=?""",(rid_id,)).fetchone()
if not r:
    print("NOT FOUND"); con.close(); sys.exit()
for k in r.keys():
    v=r[k]
    print(f"=== {k} ===")
    print(v)
print("\n--- 同卷邻近题 ---")
for x in cur.execute("SELECT id,seq,qtype,substr(stem,1,80) st,has_answer,pickable,is_final,opts_bad FROM questions WHERE resource_id=? ORDER BY seq",(r['resource_id'],)):
    print(x['id'], x['seq'], x['qtype'], "ha=",x['has_answer'],"pk=",x['pickable'],"fin=",x['is_final'],"ob=",x['opts_bad'], "|", (x['st'] or '')[:70])
con.close()
