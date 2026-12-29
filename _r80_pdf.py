# -*- coding: utf-8 -*-
import fitz, os
src=r"D:\资料库\01 教学资源\初中\七年级\数学\单元测试\湘教版\第1章 整式的乘法 单元测试卷（解析版）_2.pdf"
doc=fitz.open(src)
print("pages",doc.page_count)
for i in range(min(doc.page_count,6)):
    pg=doc[i]
    pix=pg.get_pixmap(dpi=150)
    out=rf"E:\jin\netclass\data\export\_r80_pg{i+1}.png"
    pix.save(out)
    print(out)
doc.close()
