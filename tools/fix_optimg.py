# -*- coding: utf-8 -*-
r"""fix_optimg.py —— 题干配图被塞进选项

形态：题干写着「如图」，但图片标记挂在某个选项里（多数是最后一项），
      选项尾部还常拖着图注、「图一 图二」甚至下一题。

判据：stem 无 【IMG】；options 恰好 1 项含 【IMG】；stem 含 如图|图中|图所示|图示。
处置：
  · 图高 ≥700（整页/半页，必然带着别题）           → 出池
  · 图片标记后面还跟着文字（图注/下一题/分节标题）  → 出池
  · 干净的单张配图                                → 从选项剪切，挂到题干末尾
默认 dry-run。
"""
import sqlite3, re, json, os, sys, csv
from PIL import Image

DB = r'E:\jin\netclass\data\app.db'
OUT = r'E:\jin\netclass\data\export\配图移回题干_20261205.csv'
MEDIA = r'E:\jin\netclass\data\media'
APPLY = '--apply' in sys.argv
IMG = re.compile(r'【IMG:([^】]*)】')
HINT = re.compile(r'如图|图中|图所示|图示')

c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row
rows = c.execute("select id,resource_id,seq,stem,options from questions q "
                 "where q.pickable=1 and q.qtype in ('choice','multi') "
                 "and q.options like '%【IMG:%' and q.stem not like '%【IMG:%'").fetchall()

move, drop, skip = [], [], 0
for r in rows:
    if not HINT.search(r['stem'] or ''):
        skip += 1
        continue
    try:
        opts = json.loads(r['options'] or '[]')
    except Exception:
        skip += 1
        continue
    idx = [i for i, o in enumerate(opts) if IMG.search(o or '')]
    if len(idx) != 1:
        skip += 1
        continue
    i = idx[0]
    o = opts[i]
    m = IMG.search(o)
    tail = o[m.end():].strip()
    head = o[:m.start()].strip()
    fn = m.group(1)
    p = os.path.join(MEDIA, str(r['resource_id']), fn)
    h = 0
    try:
        if os.path.exists(p):
            h = Image.open(p).height
    except Exception:
        h = 999999                     # 图坏了，按大图处理
    if h >= 700:
        drop.append((r, fn, h, '整页图'))
        continue
    if tail:
        drop.append((r, fn, h, '标记后有文字: ' + tail[:24]))
        continue
    if not head:
        skip += 1                      # 整个选项就是一张图，那是图形选项
        continue
    move.append((r, i, fn, head))

print('待移回题干 %d 题，出池 %d 题，跳过 %d 题' % (len(move), len(drop), skip))
for r, i, fn, head in move[:5]:
    print('  #%d 卷%d 第%d项 %s | 选项: %r' % (r['id'], r['resource_id'], i + 1, fn, head[:30]))
for r, fn, h, why in drop[:5]:
    print('  ✗ #%d 卷%d %s h=%d %s' % (r['id'], r['resource_id'], fn, h, why))

with open(OUT, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f)
    w.writerow(['题id', '卷id', 'seq', '处置', '图', '图高', '原因', '题干'])
    for r, i, fn, head in move:
        w.writerow([r['id'], r['resource_id'], r['seq'], '移回题干', fn, '', '', (r['stem'] or '')[:150]])
    for r, fn, h, why in drop:
        w.writerow([r['id'], r['resource_id'], r['seq'], '出池', fn, h, why, (r['stem'] or '')[:150]])
print('清单 ->', OUT)

if not APPLY:
    print('dry-run。加 --apply 执行。')
    c.close(); sys.exit()

for r, i, fn, head in move:
    opts = json.loads(r['options'])
    opts[i] = head
    stem = (r['stem'] or '').rstrip()
    new_stem = stem + '\n【IMG:%s】' % fn
    c.execute('update questions set stem=?,options=? where id=?',
              (new_stem, json.dumps(opts, ensure_ascii=False), r['id']))
for r, fn, h, why in drop:
    c.execute('update questions set pickable=0 where id=?', (r['id'],))
c.commit()
print('完成：移回 %d，出池 %d' % (len(move), len(drop)))
c.close()
