# -*- coding: utf-8 -*-
r"""fix_ana_sec2.py —— 解析尾部的超长分节标题（截断式）

上一版限行 ≤60 字，漏掉了「三、解答题：共70分.解答应写出文字说明…（一）必考题：共60分.」
这类长行。这里不限长度，但只认**尾部 3 行内**的节标题，从那里截断，前面的解析保留。
语文卷「（二）语言文字运用Ⅱ（本题共3小题，10分）」后面还跟着阅读材料，不在尾部，不动。
"""
import sqlite3, re, sys, csv

DB = r'E:\jin\netclass\data\app.db'
OUT = r'E:\jin\netclass\data\export\解析分节标题_补_20261205.csv'
APPLY = '--apply' in sys.argv

SEC = re.compile(
    r'^\s*(?:[（(]?[一二三四五六七八九十]+[)）]?[、.．]\s*)'
    r'(?:单项?选择题|多项?选择题|双项选择题|选择题|填空题|解答题|计算题|'
    r'作图题|实验探究题|实验题|简答题|判断题|综合题|必考题)')

c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row
rows = list(c.execute(
    "select id,resource_id,seq,analysis from questions where pickable=1 and "
    "(analysis like '%解答题%' or analysis like '%选择题%' or analysis like '%填空题%' "
    "or analysis like '%实验探究题%')"))
print('候选 %d' % len(rows))

plan = []
for r in rows:
    a = r['analysis'] or ''
    lines = a.split('\n')
    idx = None
    for i in range(len(lines) - 1, max(len(lines) - 4, -1), -1):
        if SEC.match(lines[i].strip()):
            idx = i
            break
    if idx is None or idx == 0:
        continue
    head = '\n'.join(lines[:idx]).rstrip()
    if len(re.sub(r'\s+', '', head)) < 10:
        continue
    plan.append((r, head))

print('需截断 %d 题' % len(plan))
for r, h in plan[:6]:
    print('  #%d 卷%d' % (r['id'], r['resource_id']))
    print('    删:', repr((r['analysis'] or '').split('\n')[-1][:90]))
    print('    尾:', repr(h[-70:]))

with open(OUT, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f)
    w.writerow(['题id', '卷id', 'seq', '截断后尾部'])
    for r, h in plan:
        w.writerow([r['id'], r['resource_id'], r['seq'], h[-100:]])
print('清单 ->', OUT)

if not APPLY:
    print('dry-run。加 --apply 执行。')
    c.close(); sys.exit()

for r, h in plan:
    c.execute('update questions set analysis=? where id=?', (h, r['id']))
c.commit()
print('已截断 %d 题' % len(plan))
c.close()
