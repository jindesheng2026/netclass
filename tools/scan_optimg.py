# -*- coding: utf-8 -*-
r"""scan_optimg.py —— 题干配图被塞进选项、且是整页大图

A 配图错位：options 里恰好 1 个选项带【IMG】，且题干含 如图|图中|图所示
B 整页图：该图 >150KB 或 宽高比在 0.55~0.85（A4 竖版）且高 >800
只统计。
"""
import sqlite3, re, json, os, csv
from PIL import Image

DB = r'E:\jin\netclass\data\app.db'
OUT = r'E:\jin\netclass\data\export\配图错位选项_20261205.csv'
MEDIA = r'E:\jin\netclass\data\media'
IMG = re.compile(r'【IMG:([^】]*)】')
HINT = re.compile(r'如图|图中|图所示|图示')

c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row
rows = c.execute("select q.id,q.resource_id,q.seq,q.stem,q.options from questions q "
                 "where q.pickable=1 and q.qtype in ('choice','multi') and q.options like '%【IMG:%'").fetchall()

A, B = [], []
for r in rows:
    try:
        opts = json.loads(r['options'] or '[]')
    except Exception:
        continue
    withimg = [i for i, o in enumerate(opts) if IMG.search(o or '')]
    if len(withimg) != 1 or not HINT.search(r['stem'] or ''):
        continue
    A.append(r)
    fn = IMG.search(opts[withimg[0]]).group(1)
    p = os.path.join(MEDIA, str(r['resource_id']), fn)
    if not os.path.exists(p):
        continue
    sz = os.path.getsize(p)
    try:
        im = Image.open(p)
        w, h = im.width, im.height
    except Exception:
        w = h = 0
    asp = (w / float(h)) if h else 0
    if sz > 150000 or (0.5 <= asp <= 0.9 and h >= 800):
        B.append((r, fn, w, h, sz, withimg[0]))

print('A 配图错进选项 %d 题 / %d 卷' % (len(A), len(set(x['resource_id'] for x in A))))
print('B 其中整页大图 %d 题 / %d 卷' % (len(B), len(set(x[0]['resource_id'] for x in B))))
for r, fn, w, h, sz, i in B[:10]:
    print('  #%d 卷%d 放到第%d项 %s %dx%d %dKB' % (r['id'], r['resource_id'], i + 1, fn, w, h, sz // 1024))

with open(OUT, 'w', encoding='utf-8-sig', newline='') as f:
    wr = csv.writer(f)
    wr.writerow(['题id', '卷id', 'seq', '图文件', '宽', '高', '字节', '在第几项', '题干'])
    for r, fn, w, h, sz, i in B:
        wr.writerow([r['id'], r['resource_id'], r['seq'], fn, w, h, sz, i + 1, (r['stem'] or '')[:150]])
print('清单 ->', OUT)
c.close()
