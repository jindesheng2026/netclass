import sys; sys.path.insert(0,r"E:\jin\netclass")
import db, pymupdf as fitz
JS=[(2227065,743310,"样本容量"),(2229589,743315,"无解"),(1874443,732715,"恰有三个整数解")]
for qid,rid,kw in JS:
    p=db.q1("select path,name from resources where id=?",(rid,))
    doc=fitz.open(p["path"]); print("\n###",qid,p["name"][:40],"页",len(doc))
    for pno in range(len(doc)):
        t=doc[pno].get_text()
        if kw in t:
            i=t.find(kw)
            print(" p%d: %s"%(pno+1, t[max(0,i-150):i+150].replace("\n","⏎")))
    doc.close()
