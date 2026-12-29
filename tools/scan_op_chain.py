# -*- coding: utf-8 -*-
r"""scan_op_chain.py —— 连续运算符（根号/分数整体丢失）

形态：`设S = 1+ + + 1+ + + L+ 1+ + ，求…`  +  下一行 `12 22 22 32 20232 20242`
     原式是根号套分式，根号、分数线都不进文本层，只剩分子 1 和加号。
判据：题干里出现两个及以上运算符，中间只有空白。
      排除 `+ -` 这种带符号数（要求第二个运算符后还有操作数或另接运算符）。
默认 dry-run。
"""
import sqlite3, re, sys, csv

DB = r'E:\jin\netclass\data\app.db'
OUT = r'E:\jin\netclass\data\export\连续运算符_20261205.csv'
APPLY = '--apply' in sys.argv

# 两个运算符之间只有空白
PAT = re.compile(r'[0-9][+\-×÷][ \t　]+[+\-×÷]')
# 紧跟等号再运算符（`+ = -`）
PAT2 = re.compile(r'[0-9][+×÷][ \t　]+=[ \t　]*[+\-×÷]')

c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row
rows = c.execute("select q.id,q.resource_id,q.seq,q.qtype,q.stem,r.subject "
                 "from questions q join resources r on r.id=q.resource_id "
                 "where q.pickable=1").fetchall()
hit = []
for r in rows:
    s = r['stem'] or ''
    m = PAT.search(s) or PAT2.search(s)
    if m:
        hit.append((r, m))

print('连续运算符 %d 题 / %d 卷' % (len(hit), len(set(x[0]['resource_id'] for x in hit))))
from collections import Counter
print(Counter(x[0]['subject'] for x in hit).most_common())
for r, m in hit[:12]:
    print('  #%d 卷%d | %r' % (r['id'], r['resource_id'],
                               (r['stem'] or '').replace('\n', '⏎')[max(0, m.start() - 24):m.end() + 20]))

with open(OUT, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f)
    w.writerow(['题id', '卷id', 'seq', '科目', '题型', '题干'])
    for r, m in hit:
        w.writerow([r['id'], r['resource_id'], r['seq'], r['subject'], r['qtype'],
                    (r['stem'] or '').replace('\n', ' / ')[:220]])
print('清单 ->', OUT)

if not APPLY:
    print('dry-run。加 --apply 执行。')
c.close()


