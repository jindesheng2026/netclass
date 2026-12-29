# -*- coding: utf-8 -*-
"""扫选项/题干引用的图，找「整页级大块」——PDF 按页/网格切块导致跨题混排的图
判据: 位图 w>=700 且 h>=700 且 0.60<=asp<=1.75 (近方大块)
"""
import sys, os, re, json, collections
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT); os.chdir(ROOT)
from PIL import Image
import db

def scan(field, out):
    rows = db.qall("SELECT id, resource_id, %s AS t FROM questions WHERE %s LIKE '%%【IMG:%%'" % (field, field))
    print('题数', len(rows), flush=True)
    hits, done = [], 0
    for r in rows:
        for n in re.findall(r'【IMG:([^】]+)】', r['t'] or ''):
            p = os.path.join('data', 'media', str(r['resource_id']), n)
            if not os.path.exists(p): continue
            try:
                w, h = Image.open(p).size
            except Exception:
                continue
            done += 1
            if w >= 700 and h >= 700 and 0.60 <= (w / h) <= 1.75:
                hits.append({'qid': r['id'], 'rid': r['resource_id'], 'field': field,
                             'img': n, 'w': w, 'h': h})
        if len(hits) and len(hits) % 200 == 0:
            print('  命中累计', len(hits), flush=True)
    print('[%s] 读图 %d，命中近方大块 %d' % (field, done, len(hits)), flush=True)
    return hits

h1 = scan('options', None)
h2 = scan('stem', None)
allh = h1 + h2
json.dump(allh, open('data/_big_frag.json', 'w', encoding='utf-8'), ensure_ascii=False)
import csv
with open('data/整页大块图_清单.csv', 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.DictWriter(f, fieldnames=['qid', 'rid', 'field', 'img', 'w', 'h'])
    w.writeheader(); w.writerows(allh)
# 同卷同尺寸重复(网格切页特征)
c = collections.Counter((x['rid'], x['w'], x['h']) for x in allh)
grid = {k: v for k, v in c.items() if v >= 3}
print('同卷同尺寸重复>=3 的卷尺寸组', len(grid))
json.dump({('%s|%s|%s' % k): v for k, v in grid.items()}, open('data/_grid_rids.json', 'w', encoding='utf-8'), ensure_ascii=False)
print('DONE')
