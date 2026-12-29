# -*- coding: utf-8 -*-
import sqlite3, os, sys, io
os.chdir(r"E:\jin\netclass"); sys.path.insert(0, r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900); c.execute("PRAGMA busy_timeout=900000")
ids=[1786097,2109015,1968281]
for qid in ids:
    r=c.execute("""SELECT q.id,q.resource_id,q.seq,q.qtype,q.stem,q.options,q.answer,q.analysis,
        q.images,q.has_answer,q.pickable,q.is_final,q.opts_bad,r.name
        FROM questions q LEFT JOIN resources r ON q.resource_id=r.id WHERE q.id=?""",(qid,)).fetchone()
    if not r:
        print(f"\n===== #{qid} 不存在"); continue
    qid2,rid,seq,qtype,stem,opts,ans,ana,images,ha,pk,fin,ob,name=r
    print(f"\n===== #{qid2} rid={rid} seq={seq} {qtype} ha={ha} pk={pk} fin={fin} ob={ob}")
    print("卷名:",name)
    print("images:",images)
    print("--STEM--"); print(stem)
    print("--OPTIONS--"); print(opts)
    print("--ANSWER--"); print(ans)
    print("--ANALYSIS--"); print(ana)
c.close()
