import sys; sys.path.insert(0,r"E:\jin\netclass")
import db, pymupdf as fitz
p=db.q1("select path from resources where id=?",(732267,))["path"]
doc=fitz.open(p); t=doc[24].get_text()
i=t.find("5．为了丰富")
print(t[i:i+950].replace("\n","⏎"))
print("===== p26")
print(doc[25].get_text()[:700].replace("\n","⏎"))
doc.close()
