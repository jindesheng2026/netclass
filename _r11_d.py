import sys, os; sys.path.insert(0,r"E:\jin\netclass")
import db, pymupdf as fitz
OUT=r"E:\jin\netclass\data\export"
def shot(qid,page,kw=None,dpi=210):
    r=db.q1("select r.path from questions q join resources r on r.id=q.resource_id where q.id=?",(qid,))
    doc=fitz.open(r["path"]); pg=doc[page-1]
    if kw:
        rs=pg.search_for(kw)
        if rs:
            rr=rs[0]; clip=fitz.Rect(40,max(0,rr.y0-60),pg.rect.x1-30,min(pg.rect.y1,rr.y0+340))
        else: clip=pg.rect
    else: clip=pg.rect
    o=os.path.join(OUT,"q%d_p%d_full_20261214.png"%(qid,page))
    pg.get_pixmap(clip=clip,dpi=dpi).save(o); print(o); doc.close()
shot(1869726,2,"如果")
shot(2089310,15,"达州")
