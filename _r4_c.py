import sys; sys.path.insert(0,r"E:\jin\netclass")
import db, pymupdf as fitz
def shot(rid,pno,kw,tag,pad=60):
    p=db.q1("select path from resources where id=?",(rid,))["path"]
    doc=fitz.open(p); pg=doc[pno-1]
    rs=pg.search_for(kw)
    if not rs: print(tag,"未找到",kw); doc.close(); return
    r=rs[0]
    clip=fitz.Rect(max(0,r.x0-40),max(0,r.y0-70),min(pg.rect.x1,r.x1+520),min(pg.rect.y1,r.y1+250))
    out=r"E:\jin\netclass\data\export\%s_20261214.png"%tag
    pg.get_pixmap(clip=clip,dpi=200).save(out)
    print(out, clip)
    doc.close()
shot(742726,1,"下列运算正确的是","q2144143_p1")
shot(743227,3,"同类项的是","q2259320_p3")
shot(741595,1,"结果正确的是","q2139971_p1")
p=db.q1("select path from resources where id=?",(741595,))["path"]
doc=fitz.open(p)
for pno in (9,10,11):
    print("=== p%d"%(pno+1))
    print(doc[pno].get_text()[:700].replace("\n","⏎"))
doc.close()
