import sys, os; sys.path.insert(0,r"E:\jin\netclass")
import db, pymupdf as fitz
from PIL import Image
B=r"E:\jin\netclass\data\media\743351"
for f in ("p743351_x11_4_54.png","p743351_x11_5_558.png","p743351_x11_6_559.png","p743351_x11_7_560.png"):
    p=os.path.join(B,f)
    print(f, Image.open(p).size if os.path.exists(p) else "缺失")
p=db.q1("select path from resources where id=?",(743351,))["path"]
doc=fitz.open(p); print("页",len(doc))
for pno in range(min(len(doc),80)):
    t=doc[pno].get_text()
    if "两个完全一样的直角三角形" in t:
        i=t.find("两个完全一样")
        print(" p%d: %s"%(pno+1,t[max(0,i-60):i+330].replace("\n","⏎")))
doc.close()
