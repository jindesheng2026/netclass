import sys, json; sys.path.insert(0,r"E:\jin\netclass")
import db
for qid in (2108654,1644948,2126685,1872969,2134696):
    r=db.q1("select q.id,q.resource_id,q.seq,q.qtype,q.stem,q.options,q.answer,q.analysis,q.pickable,r.name,r.path from questions q join resources r on r.id=q.resource_id where q.id=?",(qid,))
    if not r: print(qid,"不存在"); continue
    print("="*74)
    print("id",r["id"],"rid",r["resource_id"],"seq",r["seq"],r["qtype"],"pickable",r["pickable"])
    print("卷",r["name"][:46],"|",r["path"][:90])
    print("stem:",(r["stem"] or "").replace("\n"," ⏎ ")[:420])
    try: print("opts:",json.loads(r["options"] or "[]"))
    except Exception: print("opts:",(r["options"] or "")[:260])
    print("ans:",(r["answer"] or "")[:140])
    print("ana:",(r["analysis"] or "").replace("\n"," ⏎ ")[:420])
