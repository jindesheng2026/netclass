import sys, os; sys.path.insert(0,r"E:\jin\netclass")
import db, pymupdf as fitz
OUT=r"E:\jin\netclass\data\export"
r=db.q1("select r.path from questions q join resources r on r.id=q.resource_id where q.id=2123603")
doc=fitz.open(r["path"])
for i in range(len(doc)):
    if "4x" in doc[i].get_text().replace(" ","") and "﹣9" in doc[i].get_text().replace(" ",""):
        print("命中 p%d"%(i+1))
        doc[i].get_pixmap(dpi=150).save(os.path.join(OUT,"q2123603_p%d_20261214.png"%(i+1)))
        break
doc.close()
