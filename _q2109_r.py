# -*- coding: utf-8 -*-
import os, json
import pymupdf as fitz
from PIL import Image
P1 = r"D:\资料库\01 教学资源\初中\七年级\数学\统考真题\期末\2022-2023学年深圳市南山区7下期末数学试卷及答案.pdf"
MED = r"E:\jin\netclass\data\media\742728"
print("现有文件:", os.listdir(MED))
for f in os.listdir(MED):
    p = os.path.join(MED, f)
    try:
        im = Image.open(p); print("  ", f, im.size)
    except Exception as e: print("  ", f, e)
doc = fitz.open(P1)
pg = doc[5]
for k in ("图1", "图2", "图3"):
    r = pg.search_for(k)
    print(k, r)
doc.close()
