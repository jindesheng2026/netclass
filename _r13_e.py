import sys, os; sys.path.insert(0,r"E:\jin\netclass")
import db, pymupdf as fitz
OUT=r"E:\jin\netclass\data\export"
r=db.q1("select r.path from questions q join resources r on r.id=q.resource_id where q.id=2123603")
doc=fitz.open(r["path"])
for p in (20,21,22):
    doc[p-1].get_pixmap(dpi=150).save(os.path.join(OUT,"q2123603_p%d_20261214.png"%p))
doc.close(); print("ok")
