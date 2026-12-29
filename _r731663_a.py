import sys, os, json, time
sys.path.insert(0, r"E:\jin\netclass")
import db, parser
for rid in (731663, 737469):
    r=db.q1("select * from resources where id=?",(rid,))
    t0=time.time()
    st,qs,msg,quality=parser.parse_resource(r)
    print("="*78)
    print("RID",rid,"status",st,"题数",len(qs),"msg",str(msg)[:120],"耗时",round(time.time()-t0,1))
    for q in qs:
        print(q.get("seq"), q.get("qtype"), "|", (q.get("answer") or "")[:40], "|", (q.get("stem") or "")[:60].replace("\n"," "))
