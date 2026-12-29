# -*- coding: utf-8 -*-
import fitz, os
p=r"E:\jin\netclass\data\export\_r95_14707.pdf"
doc=fitz.open(p)
hit=None
for i,pg in enumerate(doc):
    if "3亿" in pg.get_text() or "5亿" in pg.get_text() or ("增长率" in pg.get_text() and "投入" in pg.get_text()):
        hit=i; break
print("页数",len(doc),"命中",hit)
if hit is not None:
    pix=doc[hit].get_pixmap(matrix=fitz.Matrix(2,2))
    out=r"E:\jin\netclass\data\export\_r95_14707_p%d.png"%(hit+1)
    pix.save(out); print("存",out)
doc.close()
