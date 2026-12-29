# -*- coding: utf-8 -*-
import fitz, sys, io
sys.stdout=io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
pdf=r"E:\BaiduNetdiskDownload\初中整理266\九年级\中考专项\数学中考专项\中考数学专题复习\2025年中考数学试卷（（51份）\2025年甘肃兰州中考数学试卷.pdf"
doc=fitz.open(pdf); print("pages",doc.page_count)
for i,page in enumerate(doc):
    t=page.get_text()
    if "最小的数" in t:
        print("HIT",i+1); print(t[:1200])
        pix=page.get_pixmap(dpi=150); out=rf"E:\jin\netclass\data\export\_r90_lz_p{i+1}.png"; pix.save(out); print("saved",out)
doc.close()
