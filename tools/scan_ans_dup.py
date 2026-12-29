# -*- coding: utf-8 -*-
r"""scan_ans_dup.py —— D130 补丁：答案=题干，但两边图不同（整页扫图）

D130 原判据要求 answer 与 stem 去 IMG 后相等，但为排除作图题（题干有空图、
答案是画好的图），当时加了"answer 有图就跳过"。结果漏了这种：
answer 就是 stem 的复制，只把整页扫图换成了另一页的同一题。

补丁判据：
  answer 去 IMG、去空白后 == stem 去 IMG、去空白后
  且 answer 或 stem 里的图有高 ≥700 的整页图
  → 判为答案缺失，出池
默认 dry-run。
"""
import sqlite3, re, sys, json, os, csv
from PIL import Image

DB = r'E:\jin\netclass\data\app.db'
MED = r'E:\jin\netclass\data\media'
OUT = r'E:\jin\netclass\data\export\答案复制题干_20261205.csv'
APPLY = '--apply' in sys.argv
IMG = re.compile(r'【IMG:([^】]+)】')
WS = re.compile(r'\s+')


def norm(s):
    return WS.sub('', IMG.sub('', s or ''))


def tall(rid, s):
    for fn in IMG.findall(s or ''):
        p = os.path.join(MED, str(rid), fn)
        if os.path.exists(p):
            try:
                im = Image.open(p)
                if im.height >= 700:
                    return True, '%dx%d' % (im.width, im.height)
            except Exception:
                pass
    return False, ''


c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row
rows = c.execute("select q.id,q.resource_id,q.seq,q.stem,q.answer,r.subject "
                 "from questions q join resources r on r.id=q.resource_id "
                 "where q.pickable=1 and q.has_answer=1").fetchall()
hit = []
for r in rows:
    a, s = norm(r['answer']), norm(r['stem'])
    if not a or a != s:
        continue
    t1, d1 = tall(r['resource_id'], r['answer'])
    t2, d2 = tall(r['resource_id'], r['stem'])
    if t1 or t2:
        hit.append((r, d1 or d2))

print('答案复制题干（含整页图）%d 题 / %d 卷' % (len(hit), len(set(x[0]['resource_id'] for x in hit))))
from collections import Counter
print(Counter(x[0]['subject'] for x in hit).most_common())
for r, d in hit[:6]:
    print('  #%d 卷%d 图%s | %r' % (r['id'], r['resource_id'], d, (r['stem'] or '')[:60]))

with open(OUT, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f)
    w.writerow(['题id', '卷id', 'seq', '科目', '图尺寸', '题干'])
    for r, d in hit:
        w.writerow([r['id'], r['resource_id'], r['seq'], r['subject'], d,
                    (r['stem'] or '').replace('\n', ' / ')[:200]])
print('清单 ->', OUT)

if not APPLY:
    print('dry-run。加 --apply 执行。')
    c.close(); sys.exit()
for r, _ in hit:
    c.execute('update questions set pickable=0 where id=?', (r['id'],))
c.commit()
print('已出池 %d 题' % len(hit))
c.close()
