import pymupdf as fitz
doc=fitz.open(r"E:\jin\netclass\data\tmp_742217.pdf")
pg=doc[7]
rs=pg.search_for("长方形纸带")
print("rects",rs)
if rs:
    r=rs[0]
    clip=fitz.Rect(40, max(0,r.y0-30), pg.rect.x1-30, min(pg.rect.y1, r.y0+400))
    o=r"E:\jin\netclass\data\export\q2101929_p8_20261214.png"
    pg.get_pixmap(clip=clip, dpi=200).save(o); print(o, clip)
doc.close()
