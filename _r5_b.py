import sys; sys.path.insert(0,r"E:\jin\netclass")
import db, pymupdf as fitz
p=db.q1("select path,name from resources where id=?",(732267,))
doc=fitz.open(p["path"]); print(p["name"][:40],"页",len(doc))
for pno in range(len(doc)):
    t=doc[pno].get_text()
    if "甲、乙两类中学生书刊" in t or "小卖部" in t:
        i=t.find("小卖部") if "小卖部" in t else t.find("甲、乙两类")
        print("\n--- p%d"%(pno+1), t[max(0,i-80):i+520].replace("\n","⏎"))
doc.close()
