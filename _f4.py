import sys; sys.path.insert(0,r"E:\jin\netclass")
import db
Q="select count(*) n from questions q join resources r on r.id=q.resource_id where q.pickable=1 and q.stem not like '%【IMG:%' and (q.stem like '%折叠%' or q.stem like '%纸片%' or q.stem like '%对折%' or q.stem like '%翻折%') and r.subject='数学' and r.stage='初中'"
print("数学初中·折叠无图", db.q1(Q)["n"])
Q2=Q+" and q.qtype in ('solve','fill','choice') and length(q.stem)>25"
print("  +题干>25字", db.q1(Q2)["n"])
Q3="select count(*) n from questions q where q.pickable=1 and q.stem not like '%【IMG:%' and (q.stem like '%折叠%' or q.stem like '%纸片%') and q.analysis like '%如图%'"
print("解析提到如图", db.q1(Q3)["n"])
print()
for r in db.qall(Q2+" limit 5"):
    print(r["n"] if "n" in r else "")
