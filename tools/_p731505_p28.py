# -*- coding: utf-8 -*-
"""渲染原 PDF 第 28 页，核对 #1845514 的题干配图位置"""
import fitz  # PyMuPDF

PDF = r'E:\BaiduNetdiskDownload\初中整理266\七年级\七年级上册\新七上数学\华师（数学）\【华师】七上数学一课一练-新版\3.2.2 由视图到立体图形（分层练习）.pdf'
OUT = r'E:\jin\netclass\data\export\_p731505_p28.png'

doc = fitz.open(PDF)
pg = doc[27]
pix = pg.get_pixmap(dpi=150)
pix.save(OUT)
print('页数', len(doc), '已出图', pix.width, pix.height, OUT)

# 该页文本块（带坐标），定位「一个几何体」
for b in pg.get_text('blocks'):
    if '一个几何体' in b[4] or '所得到的平面图形' in b[4]:
        print('文本块', [round(x, 1) for x in b[:4]], repr(b[4][:200]))
print('本页图片数', len(pg.get_images(full=True)))
