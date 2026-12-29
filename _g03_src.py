# -*- coding: utf-8 -*-
"""回原卷取该题上下文文本"""
import io
import os
import sys

sys.path.insert(0, r"E:\jin\netclass")
os.chdir(r"E:\jin\netclass")
import sqlite3
import textkit

con = sqlite3.connect(r"E:\jin\netclass\data\app.db")
con.row_factory = sqlite3.Row
cur = con.cursor()
for qid, key in ((1700868, u'侧面展开图的面积'), (1752126, u'若4m')):
    r = cur.execute('select q.resource_id, q.seq, q.stem, r.path from questions q join resources r on r.id=q.resource_id where q.id=?', (qid,)).fetchone()
    path = r['path']
    print('=' * 90, qid, 'seq', r['seq'], os.path.basename(path))
    lines, media = textkit.extract_text_lines(path, media_dir=None, prefix='r')
    hit = None
    for i, ln in enumerate(lines):
        if key in ln:
            hit = i
            break
    if hit is None:
        print('未在原卷找到关键串', key)
        continue
    for j in range(max(0, hit - 4), min(len(lines), hit + 8)):
        print(('[%d]' % j).rjust(6), lines[j][:160])
con.close()
