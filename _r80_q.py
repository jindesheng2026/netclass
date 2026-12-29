# -*- coding: utf-8 -*-
import sqlite3, os, sys, json
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900000); c.row_factory=sqlite3.Row
r=c.execute("SELECT id,resource_id,seq,qtype,stem,options,answer,analysis,images,points,score,difficulty,kp,has_answer,pickable,is_final,opts_bad,txt_bad,txt_reason,sub,src_seq FROM questions WHERE id=2132125").fetchone()
if not r:
    print("NOT FOUND"); c.close(); sys.exit()
for k in r.keys():
    v=r[k]
    if isinstance(v,str) and len(v)>600: v=v[:600]+"…"
    print(f"{k}: {v}")
# 同卷邻近题
print("\n--- 同卷邻近 ---")
for x in c.execute("SELECT id,seq,qtype,has_answer,pickable,substr(stem,1,60) s FROM questions WHERE resource_id=? ORDER BY seq",(r['resource_id'],)):
    if x['seq'] and abs(x['seq']-r['seq'])<=3:
        print(x['id'],x['seq'],x['qtype'],x['has_answer'],x['pickable'],"|",(x['s'] or '').replace("\n"," "))
print("\nrid",r['resource_id'])
c.close()
