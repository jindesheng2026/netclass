import sys, importlib
sys.path.insert(0, r"E:\jin\netclass")
import db, parser
for rid in (737469,731663):
    r=db.q1("select * from resources where id=?",(rid,))
    st,qs,msg,q=parser.parse_resource(r)
    print("="*70); print("RID",rid,"status",st,"题数",len(qs),"msg",str(msg)[:100])
    for x in qs:
        print("  seq%-3s %-6s ans=%-10s %s" % (x.get("seq"), x.get("qtype"), (x.get("answer") or "")[:8], (x.get("stem") or "")[:46].replace("\n"," ")))
