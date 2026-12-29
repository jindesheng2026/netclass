# -*- coding: utf-8 -*-
import fitz, os
ROOT=r"E:\jin\netclass"
path=r"E:\BaiduNetdiskDownload\初中整理266\七年级\七年级上册\新七上数学\七上数学【期末】考试（数学）\北京版期末试卷\【北京版】七上数学期末模拟卷01（试卷版）.pdf"
doc=fitz.open(path)
for i in [1,2]:
    pix=doc[i].get_pixmap(matrix=fitz.Matrix(2,2))
    out=os.path.join(ROOT,"data","export",f"_r96_731046_p{i+1}.png")
    pix.save(out); print("存",out)
doc.close()
