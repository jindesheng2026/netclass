import sys, os; sys.path.insert(0,r"E:\jin\netclass")
import db, pymupdf as fitz
Q={1869726:"表示-4",2148276:"每天需生产",2089310:"二元一次方程"}
OUT=r"E:\jin\netclass\data\export"
for qid,kw in Q.items():
    r=db.q1("select q.resource_id,q.seq,r.path,r.name from questions q join resources r on r.id=q.resource_id where q.id=?",(qid,))
    p=r["path"]
    print("="*70,"\n",qid,"seq",r["seq"],r["name"][:40])
    if not p or not os.path.exists(p): print("  文件不存在"); continue
    doc=fitz.open(p); hits=[i for i in range(len(doc)) if kw in doc[i].get_text()]
    print("  命中页",[h+1 for h in hits][:8],"共",len(doc))
    for h in hits[:3]:
        pg=doc[h]; rs=pg.search_for(kw)
        if rs:
            rr=rs[0]
            o=os.path.join(OUT,"q%d_p%d_20261214.png"%(qid,h+1))
            pg.get_pixmap(clip=fitz.Rect(40,max(0,rr.y0-40),pg.rect.x1-30,min(pg.rect.y1,rr.y0+300)),dpi=200).save(o); print("  →",o)
    doc.close()
