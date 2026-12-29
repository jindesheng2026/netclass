import sys, json; sys.path.insert(0,r"E:\jin\netclass")
import db
for qid in (2144143,2259320,2139971):
    r=db.q1("select q.id,q.resource_id,q.seq,q.qtype,q.stem,q.options,q.answer,q.analysis,q.pickable,r.name,r.path from questions q join resources r on r.id=q.resource_id where q.id=?",(qid,))
    print("="*72)
    print("id",r["id"],"rid",r["resource_id"],"seq",r["seq"],r["qtype"],"pickable",r["pickable"])
    print("卷",r["name"][:48], "\npath", r["path"])
    print("stem:",(r["stem"] or "").replace("\n"," ⏎ ")[:600])
    try: print("opts:",json.loads(r["options"] or "[]"))
    except Exception: print("opts:",(r["options"] or "")[:300])
    print("ans:",(r["answer"] or "")[:150])
    print("ana:",(r["analysis"] or "").replace("\n"," ⏎ ")[:700])
