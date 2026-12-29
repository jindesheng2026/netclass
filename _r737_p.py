import sys, json; sys.path.insert(0,r"E:\jin\netclass")
import db
for r in db.qall("select id,seq,qtype,stem,options from questions where resource_id=737469 and pickable=1 and seq<=6 order by seq"):
    print("-"*60); print(r["id"], r["seq"], r["qtype"]); print("STEM:", r["stem"]); print("OPTS:", r["options"])
