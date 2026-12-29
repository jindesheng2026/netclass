# -*- coding: utf-8 -*-
import fitz
p=r"E:\BaiduNetdiskDownload\初中整理266\八年级\八年级下册\八下数学\翼教版-新版\【冀教】八下数学单元检测-新版\第20章 一次函数（基础卷）.pdf"
doc=fitz.open(p)
print('页数',len(doc))
for i,pg in enumerate(doc):
    t=pg.get_text()
    if '面积' in t and ('对称' in t or '横坐标' in t or '0,1' in t or '(2,0)' in t):
        print('=== 页',i,'===')
        print(t[:1500])
