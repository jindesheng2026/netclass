# -*- coding: utf-8 -*-
import fitz, os, sys
ROOT=r"E:\jin\netclass"
jobs=[
 ("732551",r"E:\BaiduNetdiskDownload\初中整理266\七年级\七年级下册\七下数学\旧版\浙教版\【浙教】七下数学寒假预习-25春\第14讲 二元一次方程组90道计算题专项训练（9大题型）（原卷版）.pdf",["2a+b","2a+b","3Ä","新运算"]),
 ("732581",r"E:\BaiduNetdiskDownload\初中整理266\七年级\七年级下册\七下数学\旧版\浙教版\【浙教】七下数学期末专题复习-25春\【考点训练】专题02  二元一次方程组.pdf",["2a-b","2a−b","新运算"]),
 ("732802",r"E:\BaiduNetdiskDownload\初中整理266\七年级\七年级下册\七下数学\旧版\苏科版\【苏科】七下数学期末专题复习-25春\【考点清单】05 一元一次不等式.pdf",["mx","2ny","新运算"]),
 ("732864",r"E:\BaiduNetdiskDownload\初中整理266\七年级\七年级下册\七下数学\旧版\苏科版\【苏科】七下数学期末专题复习-25春\【考点训练】期末真题必刷压轴79题.pdf",["有理数对","a²","规定"]),
]
for rid,path,kws in jobs:
    if not os.path.exists(path): print("缺",rid); continue
    doc=fitz.open(path); hit=None
    for i,pg in enumerate(doc):
        t=pg.get_text()
        if any(k in t for k in kws): hit=i; break
    print(rid,"页",len(doc),"命中",hit+1 if hit is not None else None)
    if hit is not None:
        pix=doc[hit].get_pixmap(matrix=fitz.Matrix(2,2))
        out=os.path.join(ROOT,"data","export",f"_r96_{rid}_p{hit+1}.png")
        pix.save(out); print("  存",out)
    doc.close()
