import sys; sys.path.insert(0,r"E:\jin\netclass")
import db, pymupdf as fitz
p=db.q1("select path from resources where id=743315")["path"]
doc=fitz.open(p)
t=doc[76].get_text()
i=t.find("【例22】")
print("--- p77 原文")
print(t[i:i+900].replace("\n","⏎"))
doc.close()
