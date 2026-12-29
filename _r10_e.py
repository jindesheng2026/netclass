import sys, os; sys.path.insert(0,r"E:\jin\netclass")
import db, pymupdf as fitz
r=db.q1("select r.path from questions q join resources r on r.id=q.resource_id where q.id=2129761")
doc=fitz.open(r["path"])
OUT=r"E:\jin\netclass\data\export"
doc[18].get_pixmap(clip=fitz.Rect(40,560,565,820), dpi=200).save(os.path.join(OUT,"q2129761_p19_20261214.png")); print("p19")
doc[19].get_pixmap(clip=fitz.Rect(40,60,565,230), dpi=200).save(os.path.join(OUT,"q2129761_p20_20261214.png")); print("p20")
print(doc[18].get_text()[600:1100].replace("\n","⏎"))
print("----p20----"); print(doc[19].get_text()[:400].replace("\n","⏎"))
doc.close()
