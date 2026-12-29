import sys, os; sys.path.insert(0,r"E:\jin\netclass")
import db, pymupdf as fitz
r=db.q1("select r.path from questions q join resources r on r.id=q.resource_id where q.id=2129761")
doc=fitz.open(r["path"])
for i in range(len(doc)):
    t=doc[i].get_text()
    if "BAD" in t and "BCD" in t: print("命中 p%d"%(i+1), t[:300].replace("\n","⏎"))
doc.close()
