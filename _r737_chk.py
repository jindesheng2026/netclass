import sys; sys.path.insert(0,r"E:\jin\netclass")
import db
rows=db.qall("select id,seq,src_seq,pickable,length(stem) ls,substr(stem,1,20) s from questions where resource_id=737469 order by id")
print("总", len(rows))
import collections
print("pickable", collections.Counter([r["pickable"] for r in rows]))
for r in rows: print(r["id"], r["seq"], r["src_seq"], r["pickable"], r["ls"], r["s"][:20].replace("\n"," "))
