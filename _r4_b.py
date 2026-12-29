import sys; sys.path.insert(0,r"E:\jin\netclass")
import db, pymupdf as fitz
JS=[(2144143,742726,"下列运算正确的是"),(2259320,743227,"同类项的是"),(2139971,741595,"结果正确的是")]
for qid,rid,kw in JS:
    p=db.q1("select path,name from resources where id=?",(rid,))
    doc=fitz.open(p["path"]); print("\n###",qid,p["name"][:44],"页",len(doc))
    for pno in range(len(doc)):
        t=doc[pno].get_text()
        if kw in t:
            i=t.find(kw)
            print(" p%d: %s"%(pno+1,t[max(0,i-120):i+260].replace("\n","⏎")))
    doc.close()
