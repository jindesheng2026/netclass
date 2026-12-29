# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, r'E:\jin\netclass')
import pymupdf as fitz

p = r'D:\资料库\01 教学资源\初中\七年级\数学\统考真题\未标注城市\【华师】7上数学期中卷【第1-3.3章】.pdf'
doc = fitz.open(p)
print('=== p4 文本 ===')
print(doc[3].get_text()[:1500])
doc.close()
