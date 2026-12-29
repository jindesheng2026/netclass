import sys, re
sys.path.insert(0, r"E:\jin\netclass")
import db
rows=db.qall("select id,seq,stem,answer,pickable from questions where resource_id=737469 order by seq,id")
cur=None
for r in rows:
    if r["seq"]!=cur:
        cur=r["seq"]; print("\n--- seq %s" % cur)
    print("   id=%s pick=%s ans=%-10s %s" % (r["id"], r["pickable"], (r["answer"] or "")[:8], re.sub(r"\s+"," ",r["stem"] or "")[:46]))
