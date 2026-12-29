# -*- coding: utf-8 -*-
import pymupdf, pymupdf as fitz
PDF = r'E:\BaiduNetdiskDownload\初中整理266\七年级\七年级上册\新七上数学\七上数学【期中】考试（数学）\七上数学【期中考试】每日一练参考答案..pdf'
doc = fitz.open(PDF)
print('页数', len(doc))
for i, pg in enumerate(doc):
    t = pg.get_text()
    print('\n===== 第 %d 页 (%d 字) =====' % (i + 1, len(t)))
    print(t[:1500])
