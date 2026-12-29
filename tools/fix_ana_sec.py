# -*- coding: utf-8 -*-
r"""fix_ana_sec.py —— 解析里混入的分节标题

形态：解析结尾拖着「三、解答题：本题共 9 小题，共 64 分.」
      「三、解答题（本大题共7题，满分78分）」「（一）必考题：共60分」
处置：删掉匹配的整行（限长 ≤60，只认节标题形态，不看正文里的「解答」二字）
默认 dry-run。
"""
import sqlite3, re, sys, csv

DB = r'E:\jin\netclass\data\app.db'
OUT = r'E:\jin\netclass\data\export\解析分节标题_20261205.csv'
APPLY = '--apply' in sys.argv

SEC = re.compile(
    r'^\s*(?:[（(]?[一二三四五六七八九十]+[)）]?[、.．]\s*)?'
    r'(?:单项?选择题|多项?选择题|双项选择题|选择题|填空题|解答题|计算题|'
    r'作图题|实验题|简答题|判断题|综合题|必考题|选考题)\s*[（(:：]')
SEC2 = re.compile(r'^\s*.{0,8}(?:本题共|本大题共)\s*\d+\s*(?:小题|题)')

c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row
rows = list(c.execute(
    "select id,resource_id,seq,analysis from questions where pickable=1 and ("
    "analysis like '%解答题%' or analysis like '%选择题%' or analysis like '%填空题%' or "
    "analysis like '%本大题共%' or analysis like '%本题共%')"))
print('候选 %d' % len(rows))

plan = []
for r in rows:
    a = r['analysis'] or ''
    out, hit = [], 0
    for ln in a.split('\n'):
        t = ln.strip()
        if len(t) <= 60 and (SEC.match(t) or SEC2.match(t)):
            hit += 1
            continue
        out.append(ln)
    if hit:
        plan.append((r, '\n'.join(out).rstrip(), hit))

print('需清 %d 题；删行合计 %d' % (len(plan), sum(p[2] for p in plan)))
for r, a2, n in plan[:8]:
    print('  #%d 卷%d 删 %d 行' % (r['id'], r['resource_id'], n))
    print('    删前尾:', repr((r['analysis'] or '')[-80:]))
    print('    删后尾:', repr(a2[-80:]))

with open(OUT, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f)
    w.writerow(['题id', '卷id', 'seq', '删行数', '删后解析尾部'])
    for r, a2, n in plan:
        w.writerow([r['id'], r['resource_id'], r['seq'], n, a2[-100:]])
print('清单 ->', OUT)

if not APPLY:
    print('dry-run。加 --apply 执行。')
    c.close(); sys.exit()

for r, a2, n in plan:
    c.execute('update questions set analysis=? where id=?', (a2, r['id']))
c.commit()
print('已清 %d 题' % len(plan))
c.close()
