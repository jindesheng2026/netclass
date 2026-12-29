# -*- coding: utf-8 -*-
"""抽样 N 张题干图做「文字块/图形块」判定，出统计 + CSV"""
import sys
sys.path.insert(0, r'E:\jin\netclass')
import csv
import os
import random
import re
import time

import db
import imgocr

N = int(sys.argv[1]) if len(sys.argv) > 1 else 150
OUT = r'E:\jin\netclass\data\export\图片文字块_抽样_%s.csv' % time.strftime('%Y%m%d_%H%M%S')
IMG = re.compile(r'【IMG:([^】]+)】')

rows = db.qall("""SELECT q.id qid, q.resource_id rid, q.stem, r.subject
                  FROM questions q LEFT JOIN resources r ON r.id=q.resource_id
                  WHERE q.pickable=1 AND q.stem LIKE ? ORDER BY RANDOM() LIMIT ?""",
               ('%【IMG:%', N))
recs = []
t0 = time.time()
for r in rows:
    fns = IMG.findall(r['stem'] or '')
    if not fns:
        continue
    fn = fns[0]
    p = os.path.join(r'data\media', str(r['rid']), fn)
    if not os.path.exists(p):
        p = os.path.join(os.path.abspath('.'), 'data', 'media', str(r['rid']), fn)
    kind, text = imgocr.classify(p) if os.path.exists(p) else ('missing', '')
    recs.append({'qid': r['qid'], 'rid': r['rid'], 'flag': kind, 'subject': r['subject'],
                 'file': fn, 'text': text[:200]})

print('抽样 %d 题，用时 %.0fs' % (len(recs), time.time() - t0))
stat = {}
for x in recs:
    stat[x['flag']] = stat.get(x['flag'], 0) + 1
print('分布:', stat)
for k in ('text', 'mixed'):
    print('\n--- %s 例（前 6）:' % k)
    n = 0
    for x in recs:
        if x['flag'] == k and n < 6:
            n += 1
            print('  #%d %s  %s' % (x['qid'], x['file'], x['text'][:90]))

with open(OUT, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.DictWriter(f, fieldnames=['qid', 'rid', 'flag', 'subject', 'file', 'text'])
    w.writeheader()
    w.writerows(recs)
print('\n清单:', OUT)
