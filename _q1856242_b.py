import sys, re; sys.path.insert(0,r"E:\jin\netclass")
import db, pymupdf as fitz
rp=db.q1("select path,name from resources where id=731965")
print(rp["name"], "|", rp["path"])
doc=fitz.open(rp["path"]); print("页数",len(doc))
for pno in range(len(doc)):
    for kw in ("添加一个单项式","完全平方"):
        if kw in doc[pno].get_text():
            t=doc[pno].get_text()
            i=t.find("添加一个单项式")
            print("\n--- p%d「%s」"%(pno+1,kw))
            print(t[max(0,i-120):i+320].replace("\n","⏎"))
            break
doc.close()
