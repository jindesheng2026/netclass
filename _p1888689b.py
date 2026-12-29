# -*- coding: utf-8 -*-
import pymupdf, re
p=r'E:\BaiduNetdiskDownload\初中整理266\九年级\中考专项\数学中考专项\中考数学专题复习\2025年中考数学（知识点＋练习））\2025中考数学一轮复习常考题型清单\常考10 相似三角形的常考题型（9大热考题型）.pdf'
d=pymupdf.open(p)
for i,pg in enumerate(d):
    t=pg.get_text()
    if u'成都' in t:
        # 找答案区（含“答案”或“解析”）
        if u'答案' in t or u'解析' in t:
            print('=== page',i+1,'===')
            idx=t.find(u'成都')
            print(t[max(0,idx-120):idx+700])
            break
print('total',len(d))
