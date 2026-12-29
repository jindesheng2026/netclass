import sys, os; sys.path.insert(0,r"E:\jin\netclass")
import db, pymupdf as fitz
r=db.q1("select r.path from questions q join resources r on r.id=q.resource_id where q.id=2129761")
doc=fitz.open(r["path"])
OUT=r"E:\jin\netclass\data\export"
doc[4].get_pixmap(dpi=150).save(os.path.join(OUT,"q2129761_p5full_20261214.png")); print("p5 full ok")
t=doc[4].get_text(); print(t[:800].replace("\n","⏎"))
doc.close()
