import sys; sys.path.insert(0,r"E:\jin\netclass")
import db, pymupdf as fitz
for qid,rid,kw in [(2108654,742092,"500"),(2126685,739528,"倒数法"),(1872969,732681,"第二条边长为"),(2134696,741108,"的和仍是单项式")]:
    p=db.q1("select path,name from resources where id=?",(rid,))["path"]
    doc=fitz.open(p); print("\n###",qid,rid,"页",len(doc))
    for pno in range(min(len(doc),80)):
        t=doc[pno].get_text()
        if kw in t:
            i=t.find(kw)
            print(" p%d: %s"%(pno+1,t[max(0,i-160):i+300].replace("\n","⏎")))
    doc.close()
