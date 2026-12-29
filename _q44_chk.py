# -*- coding: utf-8 -*-
"""核 #2133111：4 张 png 尺寸 vs 原卷 4 个 bbox"""
import sys, os, json
sys.path.insert(0, r"E:\jin\netclass")
import pymupdf as fitz
from PIL import Image

MEDIA = r"E:\jin\netclass\data\media\740951"
imgs = ["p740951_p8_3.png", "p740951_p8_4.png", "p740951_p8_5.png", "p740951_p8_6.png"]
print("png 尺寸:")
for fn in imgs:
    with Image.open(os.path.join(MEDIA, fn)) as im:
        print("  %-24s %s  比例=%.3f" % (fn, im.size, im.size[0] / float(im.size[1])))

p = r"D:\资料库\01 教学资源\初中\七年级\数学\同步练\人教版\7.1 相交线（分层练习）.pdf"
doc = fitz.open(p)
pg = doc[7]
info = pg.get_image_info(xrefs=True)
print("\n原卷 p8 图块:")
for i, z in enumerate(info):
    b = z["bbox"]
    w, h = b[2] - b[0], b[3] - b[1]
    print("  [%d] x0=%-7.1f y0=%-7.1f w=%-6.1f h=%-6.1f 比例=%.3f xref=%s" % (
        i, b[0], b[1], w, h, w / h, z.get("xref")))
    # 该 xref 的原始像素
    try:
        px = doc.extract_image(z["xref"])
        print("       像素:", px["width"], px["height"], px["ext"])
    except Exception as e:
        print("       extract失败:", e)
doc.close()
