import sys, os, re; sys.path.insert(0,r"E:\jin\netclass")
import db
r=db.q1("select q.id,q.resource_id,q.seq,q.qtype,q.stem,q.options,q.answer,q.analysis,q.images,r.name from questions q join resources r on r.id=q.resource_id where q.id=2129761")
if not r: print("不存在"); raise SystemExit
print("rid",r["resource_id"],"seq",r["seq"],r["qtype"],"|",r["name"][:44])
for k in ("stem","options","answer","analysis","images"):
    v=r[k] or ""
    print("---",k,"len",len(v)); print(v.replace("\n"," ⏎ ")[:700])
d=r"E:\jin\netclass\data\media\%d"%r["resource_id"]
print("media dir:",d, os.path.isdir(d))
if os.path.isdir(d):
    for f in sorted(os.listdir(d))[:20]: print("   ",f)
