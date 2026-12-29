# -*- coding: utf-8 -*-
import sqlite3, sys, io
sys.stdout=io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
con=sqlite3.connect(r"E:\jin\netclass\data\app.db"); con.row_factory=sqlite3.Row
cur=con.cursor()
for rid_id in (1749801,):
    r=cur.execute("SELECT id,seq,qtype,stem,answer,analysis,has_answer,pickable FROM questions WHERE id=?",(rid_id,)).fetchone()
    for k in r.keys(): print(f"=== {k} ==="); print(r[k])
# 参照：同卷多边形边数填空答案记法
print("\n--- 同卷 fill 答案抽样 ---")
for x in cur.execute("SELECT id,stem,answer FROM questions WHERE resource_id=735640 AND qtype='fill' ORDER BY seq LIMIT 30"):
    print(x['id'], "|ans=", repr(x['answer']), "|", (x['stem'] or '')[:50])
con.close()
