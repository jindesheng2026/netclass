import sys, json, os, re; sys.path.insert(0,r"E:\jin\netclass")
import db
for qid in (2127765,2096843,2105850,1871676,1880165,1852539):
    r=db.q1("select q.id,q.resource_id,q.seq,q.qtype,q.stem,q.options,q.answer,q.analysis,r.name from questions q join resources r on r.id=q.resource_id where q.id=?",(qid,))
    print("="*70)
    if not r: print(qid,"不存在"); continue
    print("id",r["id"],"rid",r["resource_id"],"seq",r["seq"],r["qtype"],"|",r["name"][:40])
    print("stem:",(r["stem"] or "").replace("\n"," ⏎ ")[:300])
    print("opts:",(r["options"] or "")[:160])
    print("ans:",(r["answer"] or "").replace("\n"," ")[:100])
    print("ana:",(r["analysis"] or "").replace("\n"," ⏎ ")[:420])
