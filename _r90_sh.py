# -*- coding: utf-8 -*-
import fitz, sys, io, os
sys.stdout=io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
pdf=r"E:\BaiduNetdiskDownload\初中整理266\九年级\中考专项\数学中考专项\中考数学专题复习\2025年中考数学（知识点＋练习））\2025中考数学押题预测卷（一）\数学（上海卷01）.pdf"
doc=fitz.open(pdf); print("pages",doc.page_count)
for i,page in enumerate(doc):
    t=page.get_text()
    if "AD" in t and "垂足为点D" in t and ("AB=AC" in t or "AB ＝ AC" in t):
        print("HIT",i+1); print(t[:1000])
        pix=page.get_pixmap(dpi=150); out=rf"E:\jin\netclass\data\export\_r90_sh_p{i+1}.png"; pix.save(out); print("saved",out)
doc.close()
md=r"E:\jin\netclass\data\media\734627"
for f in ("p734627_p14_1.png","p734627_x3_3_54.png"):
    p=os.path.join(md,f)
    if os.path.exists(p): print(f, os.path.getsize(p))
