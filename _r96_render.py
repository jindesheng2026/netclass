# -*- coding: utf-8 -*-
import fitz, os, sys
ROOT=r"E:\jin\netclass"
jobs=[
 ("731046",r"E:\BaiduNetdiskDownload\初中整理266\七年级\七年级上册\新七上数学\七上数学【期末】考试（数学）\北京版期末试卷\【北京版】七上数学期末模拟卷01（试卷版）.pdf",["新运算","3","定义"]),
]
for rid,path,kws in jobs:
    if not os.path.exists(path): print("缺",path); continue
    doc=fitz.open(path); hit=None
    for i,pg in enumerate(doc):
        t=pg.get_text()
        if any(k in t for k in kws):
            hit=i; print(rid,"命中页",i+1,"/",len(doc)); break
    if hit is not None:
        pix=doc[hit].get_pixmap(matrix=fitz.Matrix(2,2))
        out=os.path.join(ROOT,"data","export",f"_r96_{rid}_p{hit+1}.png")
        pix.save(out); print("存",out)
    doc.close()
