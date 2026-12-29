# -*- coding: utf-8 -*-
import sys, statistics
BASE = r"E:\jin\netclass"
sys.path.insert(0, BASE)
import pymupdf
import review_kit as RK
from _pdf_sym_rebuild import radical_boxes
from _sym_rebuild2 import raw_chars, h_segments

pdf = RK.to_pdf(737982)
doc = pymupdf.open(pdf)
pg = doc[1]
for (x0, x1, ty, bb) in radical_boxes(pg.get_drawings()):
    if 280 <= ty <= 340:
        print('RAD x=%.1f..%.1f ty=%.1f bbox=(%.1f,%.1f,%.1f,%.1f) h=%.1f' % (x0, x1, ty, bb.x0, bb.y0, bb.x1, bb.y1, bb.height))
print('--- 横线 ---')
for t in h_segments(pg.get_drawings()):
    if 280 <= t[2] <= 340:
        print('H x=%.1f..%.1f y=%.1f' % t)
print('--- 字符(280-330) ---')
chars = raw_chars(pg)
for c in sorted([c for c in chars if 280 <= c['cy'] <= 330], key=lambda z: (z['cy'], z['x0'])):
    print('  cy=%6.1f x=%6.1f..%6.1f y0=%6.1f y1=%6.1f sz=%.1f %s' % (
        c['cy'], c['x0'], c['x1'], c['y0'], c['y1'], c['size'], c['c']))
doc.close()
