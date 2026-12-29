import sys, os; sys.path.insert(0,r"E:\jin\netclass")
import db, pymupdf as fitz
r=db.q1("select r.path,r.name from questions q join resources r on r.id=q.resource_id where q.id=2129761")
print(r["path"])
doc=fitz.open(r["path"]); print("页数",len(doc))
OUT=r"E:\jin\netclass\data\export"
for i,kw in ((4,"BE 平分"),(19,"BE平分"),(19,"∠BED"),(4,"140")):
    if i>=len(doc): continue
    t=doc[i].get_text()
    if kw in t: print("p%d 含 %s"%(i+1,kw))
rs=doc[4].search_for("∠BED")
print("p5 rects",rs)
if rs:
    rr=rs[0]
    doc[4].get_pixmap(clip=fitz.Rect(40,max(0,rr.y0-120),565,min(doc[4].rect.y1,rr.y0+260)),dpi=200).save(os.path.join(OUT,"q2129761_p5_20261214.png"))
    print("p5 ok")
for i in (19,20):
    if i<len(doc):
        for kw in ("∠BED","平分"):
            if kw in doc[i].get_text():
                rr=doc[i].search_for(kw)[0]
                o=os.path.join(OUT,"q2129761_p%d_20261214.png"%(i+1))
                doc[i].get_pixmap(clip=fitz.Rect(40,max(0,rr.y0-60),565,min(doc[i].rect.y1,rr.y0+400)),dpi=200).save(o)
                print("解析页 p%d →"%(i+1),o); break
doc.close()
