# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, r'E:\jin\netclass')
import pymupdf as fitz

doc = fitz.open(r'E:\jin\netclass\data\tmp_2122268.pdf')
for kw in (u'正方形纸片', u'图形①', u'图形⑦', u'边长为1'):
    pages = [i + 1 for i in range(len(doc)) if kw in doc[i].get_text()]
    print(kw, '->', pages)
# 打印前两页开头
for i in (0, 1):
    print('--- p%d ---' % (i + 1))
    print(doc[i].get_text()[:300].replace(chr(10), '~'))
doc.close()
print()
doc = fitz.open(r'E:\jin\netclass\data\tmp_2103216.pdf')
print('=== 2103216 p1 文本 ===')
print(doc[0].get_text()[:400].replace(chr(10), '~'))
print('=== p8 ===')
print(doc[7].get_text()[:400].replace(chr(10), '~'))
for pno in (0, 7):
    pg = doc[pno]
    pix = pg.get_pixmap(dpi=150)
    f = r'E:\jin\netclass\data\export\q2103216_p%d_20261214.png' % (pno + 1)
    pix.save(f)
    print('saved', f)
doc.close()
