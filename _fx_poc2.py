# -*- coding: utf-8 -*-
u"""PoC2：符号行与正文行的 x 坐标是否对得上"""
import sys, sqlite3
sys.stdout.reconfigure(encoding='utf-8')
import pdfplumber
c = sqlite3.connect(r'data\app.db', timeout=60)
p = c.execute('SELECT path FROM resources WHERE id=743366').fetchone()[0]
with pdfplumber.open(p) as pdf:
    pg = pdf.pages[8]
    chars = [x for x in pg.chars if x['text'].strip()]
for lbl, lo, hi in ((u'正文行', 174, 196), (u'符号行', 204, 226)):
    cs = sorted([x for x in chars if lo <= x['top'] <= hi], key=lambda y: y['x0'])
    print(u'\n%s  top范围 %d-%d  %d 个:' % (lbl, lo, hi, len(cs)))
    for x in cs[:40]:
        print(u'   %-3s x0=%6.1f x1=%6.1f top=%5.1f size=%4.1f' % (x['text'], x['x0'], x['x1'], x['top'], x['size']))
    if lbl.endswith(u'符号行'):
        pass
