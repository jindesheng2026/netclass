import sys; sys.path.insert(0,r"E:\jin\netclass")
import db
r=db.q1("select q.*, r.name rn, r.path rp, r.stage, r.subject from questions q join resources r on r.id=q.resource_id where q.id=?",(1856242,))
for k,v in r.items(): print(k,"=",str(v)[:400])
