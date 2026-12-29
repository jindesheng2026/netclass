# -*- coding: utf-8 -*-
import fitz, os
jobs=[
 ("736793",r"E:\BaiduNetdiskDownload\初中整理266\九年级\九年级上册(1)\九上数学\9上 数学 各版本\湘教版\【湘教】九上数学期末考试专题复习-新\【专项训练】专题02 一元二次方程.pdf","2500"),
 ("736605",r"E:\BaiduNetdiskDownload\初中整理266\九年级\九年级上册(1)\九上数学\9上 数学 各版本\华师版\【华师】九上数学期中考试专题复习-新\【华东师大】九年级数学上学期期中模拟卷.pdf","一元二次方程"),
]
OUT=r"E:\jin\netclass\data\export"
for rid,path,kw in jobs:
    if not os.path.exists(path): print(rid,"缺文件",path); continue
    doc=fitz.open(path)
    hit=None
    for i,pg in enumerate(doc):
        if kw in pg.get_text(): hit=i; break
    print(rid,"页数",len(doc),"命中页",hit)
    if hit is not None:
        pix=doc[hit].get_pixmap(matrix=fitz.Matrix(2,2))
        out=os.path.join(OUT,f"_r95_{rid}_p{hit+1}.png")
        pix.save(out); print("  存",out)
    doc.close()
