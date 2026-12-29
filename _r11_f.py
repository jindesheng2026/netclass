import sys, os; sys.path.insert(0,r"E:\jin\netclass")
import db, pymupdf as fitz
r=db.q1("select r.path from questions q join resources r on r.id=q.resource_id where q.id=2089310")
doc=fitz.open(r["path"])
pg=doc[15]; pg.get_pixmap(clip=fitz.Rect(40,20,pg.rect.x1-30,260),dpi=220).save(r"E:\jin\netclass\data\export\q2089310_p16_top_20261214.png")
print(pg.get_text()[:300]); doc.close()
