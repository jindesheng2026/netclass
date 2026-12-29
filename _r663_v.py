import sys, json, re
sys.path.insert(0, r"E:\jin\netclass")
import db
rows=db.qall("select id,seq,qtype,stem,options,answer,analysis,has_answer from questions where resource_id=731663 and pickable=1 order by seq")
print("共",len(rows))
for r in rows:
    o=json.loads(r["options"] or "[]")
    print("-"*72)
    print("#%s seq%s %s ans=%r ha=%s opts=%d" % (r["id"], r["seq"], r["qtype"], r["answer"], r["has_answer"], len(o)))
    print("STEM:", re.sub(r"\s+"," ",r["stem"])[:150])
    for i,x in enumerate(o): print("   %s: %s" % ("ABCD"[i], x))
    print("ANL:", re.sub(r"\s+"," ",r["analysis"])[:90])
