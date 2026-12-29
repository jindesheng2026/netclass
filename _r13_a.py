import sys, os; sys.path.insert(0,r"E:\jin\netclass")
import db
for qid in (2149265,2123603,2150563,1865788):
    r=db.q1("select q.id,q.resource_id,q.seq,q.qtype,q.stem,q.options,q.answer,q.analysis,r.name,r.path from questions q join resources r on r.id=q.resource_id where q.id=?",(qid,))
    print("="*70)
    if not r: print(qid,"不存在"); continue
    print(qid,"rid",r["resource_id"],"seq",r["seq"],r["qtype"],"|",r["name"][:45])
    print("PATH:",(r["path"] or "")[:110])
    for k in ("stem","options","answer","analysis"):
        v=(r[k] or "").replace("\n"," ⏎ ")
        print("--",k,"len",len(v)); print(v[:500])
