# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, r'E:\jin\netclass')
import pymupdf as fitz

P = r'E:\BaiduNetdiskDownload\初中整理266\八年级\八年级上册\八上数学\人教版\【人教】八上数学一课一练-新版\17.2 用公式法分解因式（分层练习）.pdf'
OUT = r'E:\jin\netclass\data\export'
KWS = [u'先阅读下列材料', u'整体思想', u'类比应用', u'某一个整数的平方']

print('存在', os.path.isfile(P))
d = fitz.open(P)
print('页数', d.page_count)
for k in KWS:
    pgs = []
    for i in range(d.page_count):
        if d[i].search_for(k):
            pgs.append(i + 1)
    print('  %-14s → 页 %s' % (k, pgs or '无'))

# 抽出目标页文本预览
for pno in range(d.page_count):
    t = d[pno].get_text()
    if u'整体思想' in t or u'类比应用' in t:
        print('\n===== 第 %d 页文本 =====' % (pno + 1))
        print(t[:1200])
        pix = d[pno].get_pixmap(dpi=200)
        fn = os.path.join(OUT, 'q2089574_p%d_20261214.png' % (pno + 1))
        pix.save(fn)
        print('裁图 →', fn, pix.width, pix.height)
