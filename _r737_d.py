import sys, json, re
sys.path.insert(0, r"E:\jin\netclass")
import db
for rid in (737469,731663):
    rows=db.qall("select seq,count(*) n,group_concat(id) ids,group_concat(pickable) pk from questions where resource_id=? order by seq",(rid,))
    dup=[r for r in rows if r["n"]>1]
    print("RID",rid,"总seq",len(rows),"重复seq",len(dup))
    for r in dup: print("   seq%s n=%s ids=%s pick=%s" % (r["seq"],r["n"],r["ids"],r["pk"]))
