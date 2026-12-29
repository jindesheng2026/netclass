# -*- coding: utf-8 -*-
"""按 D447 开关渲染命中题，导出每张图的 style"""
import json
import os
import re
import sqlite3
import sys

sys.path.insert(0, r"E:\jin\netclass")
os.chdir(r"E:\jin\netclass")
import app

OUT = sys.argv[1]
hit = json.load(open(r"E:\jin\netclass\data\_n05_hit.json", encoding='utf-8'))
ids = [r[0] for r in hit]
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
c.execute('PRAGMA busy_timeout=900000')
stems = {}
for i in range(0, len(ids), 800):
    part = ids[i:i + 800]
    for qid, stem in c.execute("select id,stem from questions where id in (%s)"
                               % ','.join('?' * len(part)), part):
        stems[qid] = stem
IMG_TAG = re.compile(r'<img[^>]*src="([^"]+)"[^>]*?style="([^"]*)"')
res = {}
for r in hit:
    qid, rid = r[0], r[1]
    with app.app.test_request_context('/q/%d' % qid):
        html = app.render_q(stems.get(qid) or '', rid)
    d = {}
    for m in IMG_TAG.finditer(html):
        d[m.group(1).rsplit('/', 1)[-1]] = m.group(2)
    res[str(qid)] = d
json.dump(res, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False)
print('rendered', len(res), 'D447_ON=', app.D447_ON)
