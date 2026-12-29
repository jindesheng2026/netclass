import sys, os; sys.path.insert(0,r"E:\jin\netclass")
import db
r=db.q1("select q.id,q.resource_id,q.seq,q.qtype,q.stem,q.options,q.answer,q.analysis,q.images,r.name,r.path from questions q join resources r on r.id=q.resource_id where q.id=1846806")
print("rid",r["resource_id"],"seq",r["seq"],r["qtype"],"|",r["name"][:50])
print("PATH:",r["path"][:110])
for k in ("stem","options","answer","analysis","images"):
    v=r[k] or ""
    print("--",k,"len",len(v)); print(v[:700])
