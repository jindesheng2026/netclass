# -*- coding: utf-8 -*-
r"""vec_validate.py —— 用已知卷检验矢量判据是否有效"""
import os, sys, sqlite3
sys.path.insert(0, r'E:\jin\netclass\tools')
sys.stderr = open(os.devnull, 'w')
import pymupdf

DB = r'E:\jin\netclass\data\app.db'
c = sqlite3.connect(DB)
q = c.execute


def page_score(pg):
    chars = len((pg.get_text('text') or '').strip())
    shapes = 0
    for d in pg.get_drawings():
        r = d['rect']
        if 1.0 <= r.width * r.height <= 3000 and r.height <= 45 and r.width <= 300:
            shapes += 1
    return chars, shapes


def detail(path, maxp=8):
    doc = pymupdf.open(path)
    print('  页数', doc.page_count)
    for i in range(min(maxp, doc.page_count)):
        ch, sh = page_score(doc[i])
        hot = 'HOT' if (sh >= 60 and ch <= 1500) else ''
        print('    第%-2d页 字%5d 块%5d %s' % (i + 1, ch, sh, hot))
    doc.close()


for rid, label in ((731120, '已知矢量化(17题分式只剩数字)'), (737721, '字母丢失26题'),
                   (730190, '物理卷(未分级)'), (738486, '正常卷(已重建)'),
                   (738324, '正常卷(数学公式可读)')):
    r = q('select name, path, question_count from resources where id=?', (rid,)).fetchone()
    if not r or not os.path.exists(r[1]):
        print('卷%d 缺失' % rid); continue
    print('\n卷%d %s | %s | %s题' % (rid, label, (r[0] or '')[:30], r[2]))
    detail(r[1])
c.close()
