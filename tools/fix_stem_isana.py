# -*- coding: utf-8 -*-
r"""fix_stem_isana.py —— 题干本身就是解析文本（三字段错位）

判据（任一命中即出池）：
  1) stem 以解析引导语开头：本题考查 / 本题主要考查 / 【分析】 / 【详解】 / 【解答】 / 解析：
  2) stem 含结论词：故选 / 故答案为 / 故本题选
原因：这类题的原题干在解析时被丢掉，stem 位置存的是答案解析，出卷等于把答案印在题干上。
处置：pickable=0。默认 dry-run。
"""
import sqlite3, re, sys, csv

DB = r'E:\jin\netclass\data\app.db'
OUT = r'E:\jin\netclass\data\export\题干即解析_20261205.csv'
APPLY = '--apply' in sys.argv

START = re.compile(r'^\s*(?:本题考查|本题主要考查|【分析】|【详解】|【解答】|解析\s*[:：])')
INNER = re.compile(r'故选|故答案为|故本题选')

c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row
rows = list(c.execute(
    "select id,resource_id,seq,qtype,stem,has_answer from questions where pickable=1 and ("
    "stem like '本题考查%' or stem like '本题主要考查%' or stem like '【分析】%' or "
    "stem like '【详解】%' or stem like '【解答】%' or stem like '%故选%' or "
    "stem like '%故答案为%' or stem like '%故本题选%')"))
print('候选 %d' % len(rows))

plan = []
for r in rows:
    s = r['stem'] or ''
    why = '引导语' if START.search(s) else '结论词'
    plan.append((r, why))

from collections import Counter
print('  类型分布：', dict(Counter(p[1] for p in plan)))
for r, why in plan[:4]:
    print('  [%s] #%d 卷%d %s' % (why, r['id'], r['resource_id'], r['qtype']))
    print('    %r' % (r['stem'] or '')[:150])

with open(OUT, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f)
    w.writerow(['题id', '卷id', 'seq', '类型', '命中', '题干前 100 字'])
    for r, why in plan:
        w.writerow([r['id'], r['resource_id'], r['seq'], r['qtype'], why, (r['stem'] or '')[:100]])
print('清单 ->', OUT)

if not APPLY:
    print('\ndry-run。加 --apply 执行。')
    c.close(); sys.exit()

for r, why in plan:
    c.execute('update questions set pickable=0 where id=?', (r['id'],))
c.commit()
print('已出池 %d 题' % len(plan))
c.close()
