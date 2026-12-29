# -*- coding: utf-8 -*-
import pymupdf
PDF = r'E:\BaiduNetdiskDownload\初中整理266\七年级\七年级上册\新七上数学\华师（数学）\【华师】七上数学一课一练-新版\3.2.2 由视图到立体图形（分层练习）.pdf'
doc = pymupdf.open(PDF)
for i, pg in enumerate(doc):
    t = pg.get_text()
    if '都相同' in t:
        idx = t.find('都相同')
        print('--- 第 %d 页 ---' % (i + 1))
        print(repr(t[max(0, idx - 260):idx + 320]))
