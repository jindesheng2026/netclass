import sys; sys.path.insert(0,r"E:\jin\netclass")
import db, pymupdf as fitz
rp=db.q1("select path from resources where id=731965")["path"]
doc=fitz.open(rp)
p=doc[7]
r=p.search_for("在多项式")
print("rect",r)
clip=fitz.Rect(60, r[0].y0-40, p.rect.x1-50, r[0].y0+230)
pix=p.get_pixmap(clip=clip, dpi=220)
out=r"E:\jin\netclass\data\export\q1856242_p8_20261214.png"
pix.save(out); print(out, pix.width, pix.height)
doc.close()
