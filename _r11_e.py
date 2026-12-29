import sys, os; sys.path.insert(0,r"E:\jin\netclass")
import db, pymupdf as fitz
r=db.q1("select r.path from questions q join resources r on r.id=q.resource_id where q.id=2089310")
doc=fitz.open(r["path"]); pg=doc[14]
rr=pg.search_for("达州")[0]
y1=min(pg.rect.y1-10, rr.y0+300)
pg.get_pixmap(clip=fitz.Rect(40,rr.y0+60,pg.rect.x1-30,y1),dpi=220).save(r"E:\jin\netclass\data\export\q2089310_p15_opts_20261214.png")
print("ok",rr.y0,y1,pg.rect.y1); doc.close()
