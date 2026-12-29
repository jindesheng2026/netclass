import sys, os, re; sys.path.insert(0,r"E:\jin\netclass")
import db, pymupdf as fitz
Q={2127765:"按一定规律排列",2096843:"六次四项式",2105850:"2x﹣5y+7",1871676:"定义新运算",1880165:"属于二元一次方程组的有",1852539:"天平"}
OUT=r"E:\jin\netclass\data\export"
for qid,kw in Q.items():
    r=db.q1("select q.resource_id,r.path,r.name from questions q join resources r on r.id=q.resource_id where q.id=?",(qid,))
    p=r["path"]
    print("="*70,"\n",qid,r["resource_id"],r["name"][:40],"\n",p[:110])
    if not p or not os.path.exists(p): print("  文件不存在"); continue
    doc=fitz.open(p); hits=[]
    for i in range(len(doc)):
        if kw in doc[i].get_text(): hits.append(i)
    print("  命中页:",[(h+1) for h in hits][:6],"共",len(doc),"页")
    for h in hits[:2]:
        pg=doc[h]; rs=pg.search_for(kw)
        if rs:
            rr=rs[0]; clip=fitz.Rect(40,max(0,rr.y0-25),pg.rect.x1-30,min(pg.rect.y1,rr.y0+330))
            o=os.path.join(OUT,"q%d_p%d_20261214.png"%(qid,h+1)); pg.get_pixmap(clip=clip,dpi=200).save(o); print("  →",o)
    doc.close()
