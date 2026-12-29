import sys; sys.path.insert(0,r"E:\jin\netclass")
import db, pymupdf as fitz
r=db.q1("select r.path from questions q join resources r on r.id=q.resource_id where q.id=1880165")
doc=fitz.open(r["path"])
o=r"E:\jin\netclass\data\export\q1880165_p1b_20261214.png"
doc[0].get_pixmap(clip=fitz.Rect(40,150,560,320), dpi=220).save(o); print(o,"p1")
o2=r"E:\jin\netclass\data\export\q1880165_p7_20261214.png"
for i in (6,7):
    t=doc[i].get_text()
    if "不属于二元一次方程组" in t: print("解析页 p%d"%(i+1))
doc.close()
