# -*- coding: utf-8 -*-
r"""scan_radical.py —— 根号被抽空的题（只统计）

特征：PDF 里根号是矢量线条，不在文本层，抽出来只剩被开方数，运算符消失。
判据：题干含「化简/计算/求值/根号/二次根式/算术平方根/平方根」
     且出现「数字 空格 数字」（被开方数之间原应隔着 + − × 或根号）
     且无 √、无图
"""
import sqlite3, re, csv

DB = r'E:\jin\netclass\data\app.db'
OUT = r'E:\jin\netclass\data\export\根式塌陷_20261205.csv'

KW = re.compile(r'化简|二次根式|算术平方根|根号|开平方|求值')
GAP = re.compile(r'\d\s{1,3}\d')

c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row
rows = list(c.execute(
    "select q.id,q.resource_id,q.seq,q.qtype,r.subject,q.stem,q.has_answer "
    "from questions q join resources r on r.id=q.resource_id "
    "where q.pickable=1 and r.subject in ('数学','物理','化学') "
    "and q.qtype in ('solve','fill','choice')"))
print('可算题 %d' % len(rows))

res = []
for r in rows:
    s = r['stem'] or ''
    if not KW.search(s):
        continue
    if '√' in s or '【IMG' in s or '【FIG' in s:
        continue
    if GAP.search(s):
        res.append(r)

print('根式塌陷候选 %d 题' % len(res))
from collections import Counter
print('  卷数：', len(set(r['resource_id'] for r in res)))
c2 = Counter(r['resource_id'] for r in res)
print('  单卷命中 >=3 题的卷：', sum(1 for v in c2.values() if v >= 3))

print('\n--- 样例 8 ---')
for r in res[:8]:
    print('#%d 卷%d %s' % (r['id'], r['resource_id'], r['qtype']))
    print('   %r' % (r['stem'] or '')[:150])

with open(OUT, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f)
    w.writerow(['题id', '卷id', 'seq', '类型', '题干前 150 字'])
    for r in res:
        w.writerow([r['id'], r['resource_id'], r['seq'], r['qtype'], (r['stem'] or '')[:150]])
print('清单 ->', OUT)
c.close()
