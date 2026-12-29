# -*- coding: utf-8 -*-
import fitz, sys, re
sys.path.insert(0,r'E:\jin\netclass')
p=r'E:\BaiduNetdiskDownload\初中整理266\九年级\中考专项\数学中考专项\中考数学专题复习\2025年中考数学（知识点＋练习））\2025中考数学一轮复习常考题型清单\常考10 相似三角形的常考题型（9大热考题型）.pdf'
d=fitz.open(p)
for i,pg in enumerate(d):
    t=pg.get_text()
    if u'四川成都' in t and u'黑棋' in t:
        print('=== page',i+1,'===')
        print(t[:1200])
        break
print('pages',len(d))
