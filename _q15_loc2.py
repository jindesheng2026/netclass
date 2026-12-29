# -*- coding: utf-8 -*-
"""补搜 1948501 解析页 + 1286138"""
import sys, os
sys.path.insert(0, r'E:\jin\netclass')
import pymupdf as fitz

OUT = r'E:\jin\netclass\data\export'

# 1948501：找解析版里 2n+1 ÷3^4 那题
P = r'E:\BaiduNetdiskDownload\初中整理266\八年级\八年级上册\八上数学\华师版\【华师】八上数学专项练习-新版\第11章 整式的乘除（易错题）.pdf'
doc = fitz.open(P)
print('1948501 总页', doc.page_count)
for pno in range(doc.page_count):
    t = doc[pno].get_text()
    if (u'2n+1' in t or u'2n + 1' in t) and u'同底数幂' in t:
        print('  命中 p%d' % (pno + 1))
        pix = doc[pno].get_pixmap(dpi=200)
        fn = os.path.join(OUT, 'q1948501_p%d_20261214.png' % (pno + 1))
        pix.save(fn)
        print('   →', os.path.basename(fn))
doc.close()

# 1286138
P2 = r'D:\资料库\01 教学资源\初中\八年级\数学\统考真题\期末\2021-2022学年广东省深圳市福田区八年级（下）期末数学试卷_2.pdf'
print('\n1286138 文件存在', os.path.isfile(P2))
if os.path.isfile(P2):
    doc = fitz.open(P2)
    print('  总页', doc.page_count)
    for pno in range(doc.page_count):
        t = doc[pno].get_text()
        print('  p%d 前 120 字: %s' % (pno + 1, t[:120].replace('\n', ' / ')))
        if u'分式' in t and (u'值为' in t or u'为0' in t):
            pix = doc[pno].get_pixmap(dpi=200)
            fn = os.path.join(OUT, 'q1286138_p%d_20261214.png' % (pno + 1))
            pix.save(fn)
            print('   →', os.path.basename(fn))
    doc.close()
