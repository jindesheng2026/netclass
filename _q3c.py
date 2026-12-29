import sys, re; sys.path.insert(0,r"E:\jin\netclass")
import db, pymupdf as fitz
path=db.q1("select path from resources where id=731663")["path"]
doc=fitz.open(path)
print("页数",len(doc),"| path",path[-40:])
for pno in range(len(doc)):
    t0=doc[pno].get_text()
    t1=doc[pno].get_text(sort=True)
    for kw in ("根据观察","把x","8474"):
        if kw in t0 or kw in t1:
            i=(t1.find(kw) if kw in t1 else t0.find(kw))
            print("\n--- p%d 关键词「%s」 sort=False:%s sort=True:%s"%(pno+1,kw,kw in t0,kw in t1))
            src=t1 if kw in t1 else t0
            print("   sort=True :",src[max(0,i-40):i+120].replace("\n","⏎")[:220])
            if kw in t0: print("   False     :",t0[max(0,t0.find(kw)-40):t0.find(kw)+120].replace("\n","⏎")[:220])
doc.close()
