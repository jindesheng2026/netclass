# -*- coding: utf-8 -*-
"""诊断分式被开方数：卷737982 第14题所在页的水平线/文字行几何"""
import sys, os, sqlite3
BASE = r"E:\jin\netclass"
sys.path.insert(0, BASE)
import review_kit as RK
from _pdf_sym_rebuild import page_lines
import pymupdf

conn = sqlite3.connect(os.path.join(BASE, 'data', 'app.db'))
conn.execute('PRAGMA busy_timeout=300000')
q = conn.execute("select id,resource_id,seq,stem,options,answer from questions where resource_id=737982 and seq=14 and pickable=0").fetchone()
print('题', q[0], q[2], '题干', q[3][:90])
d = dict(id=q[0], resource_id=q[1], seq=q[2], stem=q[3], options=q[4], answer=q[5])
box = RK.locate_box(d)
print('locate', box)
pdf = RK.to_pdf(737982)
doc = pymupdf.open(pdf)
pno = box['page'] - 1
pg = doc[pno]
print('\n--- drawings 水平/竖直线段 ---')
for g in pg.get_drawings():
    bb = g['rect']
    for it in g['items']:
        if it[0] != 'l':
            continue
        a, b = it[1], it[2]
        if abs(a.y - b.y) < 1.0 and abs(a.x - b.x) >= 8:
            print('  H  y=%.1f x=%.1f..%.1f len=%.1f  (rect h=%.1f w=%.1f)' % (a.y, min(a.x, b.x), max(a.x, b.x), abs(a.x - b.x), bb.height, bb.width))
print('\n--- 文字行 ---')
for cy, t in page_lines(pdf, pno, doc):
    print('  y=%6.1f | %s' % (cy, t[:110]))
doc.close()
