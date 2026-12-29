import sys, os; sys.path.insert(0,r"E:\jin\netclass")
import db, pymupdf as fitz
r=db.q1("select r.path from questions q join resources r on r.id=q.resource_id where q.id=1880165")
doc=fitz.open(r["path"])
o=r"E:\jin\netclass\data\export\q1880165_p1_20261214.png"
doc[0].get_pixmap(clip=fitz.Rect(40,300,560,560), dpi=200).save(o); print(o)
o2=r"E:\jin\netclass\data\export\q1880165_p6_20261214.png"
doc[6].get_pixmap(clip=fitz.Rect(40,300,560,700), dpi=200).save(o2); print(o2)
doc.close()
