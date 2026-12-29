import sys, os, re; sys.path.insert(0,r"E:\jin\netclass")
import db
for qid in (1869726,2148276,2089310):
    r=db.q1("select q.id,q.resource_id,q.seq,q.qtype,q.stem,q.options,q.answer,q.analysis,r.name,r.path from questions q join resources r on r.id=q.resource_id where q.id=?",(qid,))
    print("="*72)
    if not r: print(qid,"不存在"); continue
    print("id",r["id"],"rid",r["resource_id"],"seq",r["seq"],r["qtype"],"|",r["name"][:40])
    print("PATH:",(r["path"] or "")[:100])
    for k in ("stem","options","answer","analysis"):
        v=r[k] or ""
        print("--",k,"len",len(v),":",v.replace("\n"," ⏎ ")[:380])
