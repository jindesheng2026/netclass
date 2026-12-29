import sys, os; sys.path.insert(0,r"E:\jin\netclass")
import db, pymupdf as fitz
r=db.q1("select r.path from questions q join resources r on r.id=q.resource_id where q.id=1846806")
doc=fitz.open(r["path"])
for i in (9,35,36):
    pg=doc[i]
    pg.get_pixmap(dpi=150).save(r"E:\jin\netclass\data\export\q1846806_p%d_20261214.png"%(i+1))
print("ok"); doc.close()
