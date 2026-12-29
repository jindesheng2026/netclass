# -*- coding: utf-8 -*-
import fitz, os
os.chdir(r"E:\jin\netclass")
p=r"E:\BaiduNetdiskDownload\初中整理266\八年级\八年级上册\八上数学\青岛版\【青岛】八上数学一课一练-新版\5.6 实数（分层练习）.pdf"
doc=fitz.open(p)
for i,pg in enumerate(doc):
    t=pg.get_text()
    if "相反数" in t and "绝对值" in t and "解析" not in t[:30]:
        pix=pg.get_pixmap(dpi=150); pix.save(rf"data\export\_r78_stu_pg{i+1}.png")
        print("student page",i+1)
    if i>6: break
