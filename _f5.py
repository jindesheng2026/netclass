import sys; sys.path.insert(0,r"E:\jin\netclass")
import db
Q=("select q.id,q.resource_id,q.seq,q.qtype,q.stem,q.images,r.path,r.name from questions q "
   "join resources r on r.id=q.resource_id where q.pickable=1 and q.stem not like '%【IMG:%' "
   "and (q.stem like '%折叠%' or q.stem like '%纸片%' or q.stem like '%对折%' or q.stem like '%翻折%') "
   "and r.subject='数学' and r.stage='初中' and length(q.stem)>25 limit 8")
for r in db.qall(Q):
    print(r["id"], r["resource_id"], r["seq"], r["qtype"], "|", (r["stem"] or "")[:60].replace("\n"," "), "|", r["name"][:30])
    print("   ", r["path"])
