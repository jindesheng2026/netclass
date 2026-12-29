# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, r'E:\jin\netclass')
import pymupdf as fitz

p = r'D:\资料库\01 教学资源\初中\七年级\数学\单元测试\沪教版（五四制）\第11讲 相交线与平行线 单元综合检测（重点）（解析版）_2.pdf'
doc = fitz.open(p)
pg = doc[2]
print(pg.get_text()[:1400].replace(chr(10), '~'))
doc.close()
