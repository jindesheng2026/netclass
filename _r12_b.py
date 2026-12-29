import sys, os; sys.path.insert(0,r"E:\jin\netclass")
import db, pymupdf as fitz
r=db.q1("select r.path from questions q join resources r on r.id=q.resource_id where q.id=1846806")
doc=fitz.open(r["path"]); print("页数",len(doc))
for i in range(len(doc)):
    t=doc[i].get_text()
    if "热门" in t or "苏菲" in t: print("命中 p%d"%(i+1), t.count("热门"))
doc.close()
