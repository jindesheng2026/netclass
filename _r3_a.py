import sys, json; sys.path.insert(0,r"E:\jin\netclass")
import db
for qid in (2227065,2229589,1874443):
    r=db.q1("select q.id,q.resource_id,q.seq,q.qtype,q.stem,q.options,q.answer,q.analysis,q.images,q.pickable,q.has_answer,q.txt_reason,r.name,r.path,r.stage,r.subject from questions q join resources r on r.id=q.resource_id where q.id=?",(qid,))
    print("="*70)
    print("id",r["id"],"rid",r["resource_id"],"seq",r["seq"],"qtype",r["qtype"],"pickable",r["pickable"],"has_answer",r["has_answer"])
    print("卷",r["name"][:50], "|", r["stage"], r["subject"])
    print("path",r["path"])
    print("stem:",(r["stem"] or "").replace("\n"," ⏎ ")[:500])
    try: print("opts:",json.loads(r["options"] or "[]"))
    except Exception: print("opts:",r["options"][:300])
    print("answer:",(r["answer"] or "")[:120])
    print("analysis:",(r["analysis"] or "").replace("\n"," ⏎ ")[:600])
