# -*- coding: utf-8 -*-
import pymupdf
p=r'E:\BaiduNetdiskDownload\初中整理266\八年级\八年级下册\八下数学\湘教版-新版\【湘教】八下数学单元检测-新版\第4章 数据分析（测试卷）.pdf'
d=pymupdf.open(p)
print('pages',len(d))
for i,pg in enumerate(d):
    t=pg.get_text()
    if u'射击' in t:
        print('=== page',i+1,'===')
        print(t[:1200])
        break
