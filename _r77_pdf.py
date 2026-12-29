# -*- coding: utf-8 -*-
import fitz, os
os.chdir(r"E:\jin\netclass")
srcs={
 "r77a": r"E:\BaiduNetdiskDownload\初中整理266\八年级\八年级上册\八上数学\青岛版\【青岛】八上数学一课一练-新版\5.6 实数（分层练习）.pdf",
 "r77b": r"D:\资料库\01 教学资源\初中\八年级\数学\统考真题\期中\2022-2023学年深圳实验学校中学部八下期中数学试卷及答案.pdf",
}
for tag,p in srcs.items():
    if not os.path.exists(p):
        print(tag,"MISSING",p); continue
    doc=fitz.open(p); print(tag,"pages",doc.page_count)
    for i,pg in enumerate(doc):
        t=pg.get_text()
        if tag=="r77a" and ("相反数" in t and "绝对值" in t):
            pix=pg.get_pixmap(dpi=150); pix.save(rf"data\export\_{tag}_pg{i+1}.png"); print("  hit page",i+1)
        if tag=="r77b" and ("8a" in t and "因式分解" in t):
            pix=pg.get_pixmap(dpi=150); pix.save(rf"data\export\_{tag}_pg{i+1}.png"); print("  hit page",i+1)
