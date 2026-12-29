import sys, os; sys.path.insert(0,r"E:\jin\netclass")
import db, pymupdf as fitz
r=db.q1("select r.path,r.name from questions q join resources r on r.id=q.resource_id where q.id=1880165")
p=r["path"]; print(p)
doc=fitz.open(p)
for i in range(min(6,len(doc))):
    t=doc[i].get_text()
    print("---- p%d ----"%(i+1)); print(t[:500].replace("\n","⏎"))
doc.close()
