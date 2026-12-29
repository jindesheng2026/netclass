# -*- coding: utf-8 -*-
"""水印模板聚类：全库题干图的尺寸分布 + 高频窄条组抽查（D249 方案 1 改）

思路换掉「逐张 OCR」：机构水印是**同一张模板图**反复插入，尺寸恒定。
所以先按 (宽,高) 聚类，只对「高度 ≤70 且出现多次」的尺寸组各抽 3 张 OCR，
命中水印词就整组判水印 —— OCR 次数从 18 万次降到几十次。
"""
import collections
import csv
import json
import os
import pickle
import re
import sqlite3
import sys
import time

sys.path.insert(0, r'E:\jin\netclass')
DB = r'E:\jin\netclass\data\app.db'
MEDIA = r'E:\jin\netclass\data\media'
IMG = re.compile(r'【IMG:([^】]+)】')
OUT_JSON = r'E:\jin\netclass\data\_tpl_size.json'

con = sqlite3.connect(DB, timeout=180)
con.row_factory = sqlite3.Row
con.execute('PRAGMA busy_timeout=180000')

from PIL import Image
Image.MAX_IMAGE_PIXELS = 400000000

refs = collections.Counter()      # (rid, fn) -> 引用次数
t0 = time.time()
n = 0
for r in con.execute("SELECT resource_id rid, stem FROM questions WHERE stem LIKE ?", ('%【IMG:%',)):
    for fn in IMG.findall(r['stem'] or ''):
        refs[(r['rid'], fn)] += 1
        n += 1
print('引用 %d 次，去重图 %d 张（%.0fs）' % (n, len(refs), time.time() - t0))

size = {}
bad = 0
for i, (rid, fn) in enumerate(refs, 1):
    p = os.path.join(MEDIA, str(rid), fn)
    if not os.path.exists(p):
        bad += 1
        continue
    try:
        with Image.open(p) as im:
            size[(rid, fn)] = im.size
    except Exception:
        bad += 1
print('读到尺寸 %d，缺失/坏图 %d（总 %.0fs）' % (len(size), bad, time.time() - t0))

cnt = collections.Counter(size.values())
print('\n最高频尺寸（前 25）:')
for (w, h), c in cnt.most_common(25):
    print('  %5d×%-4d  %6d 张' % (w, h, c))

with open(OUT_JSON, 'w', encoding='utf-8') as f:
    json.dump({'size': {'%d|%s' % (k[0], k[1]): list(v) for k, v in size.items()},
               'cnt': {'%d|%d' % k: v for k, v in cnt.items()}}, f)
with open(OUT_JSON.replace('.json', '.pkl'), 'wb') as f:
    pickle.dump(size, f, protocol=4)
print('\n落盘', OUT_JSON)
