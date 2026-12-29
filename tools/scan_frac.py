# -*- coding: utf-8 -*-
r"""scan_frac.py —— 分式/代数式塌陷（只统计）

现象：分式的分数线、根号、括号是矢量线条，不在文本层。抽出来只剩碎片：
      先化简，再求值： ，其中 x 为分式方程 的根．
      +6 +2 2 3
判据：题干含「化简/求值/计算/解方程」，且至少 2 行是碎片行
      碎片行 = 长度 ≤20、只由数字/运算符/单字母/指数构成、不含汉字
"""
import sqlite3, re, csv

DB = r'E:\jin\netclass\data\app.db'
OUT = r'E:\jin\netclass\data\export\分式塌陷_20261205.csv'

KW = re.compile(r'化简|求值|计算|解方程|因式分解|分解因式')
FRAG = re.compile(r'^[\d\s\.\-+×÷=／/()（）\[\]a-zA-Z²³⁴⁰¹⁵⁶⁷⁸⁹]+$')
OP = re.compile(r'[\d+\-×÷=/]')

c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row
rows = list(c.execute(
    "select q.id,q.resource_id,q.seq,q.qtype,r.subject,q.stem from questions q "
    "join resources r on r.id=q.resource_id "
    "where q.pickable=1 and r.subject in ('数学','物理','化学') "
    "and q.qtype in ('solve','fill','choice')"))
print('可算题 %d' % len(rows))

res = []
for r in rows:
    s = r['stem'] or ''
    if len(s) < 20 or not KW.search(s):
        continue
    lines = [x.strip() for x in s.split('\n') if x.strip()]
    frag = [x for x in lines
            if len(x) <= 20 and FRAG.match(x) and OP.search(x)
            and not re.search(r'[\u4e00-\u9fa5]', x)]
    if len(frag) >= 2:
        res.append((r, len(frag)))

print('分式塌陷候选 %d 题' % len(res))
byres = {}
for r, n in res:
    byres.setdefault(r['resource_id'], []).append(r['id'])
print('  涉及卷 %d 份' % len(byres))
hot = {k: v for k, v in byres.items() if len(v) >= 3}
print('  单卷 ≥3 题的卷 %d 份（%d 题）' % (len(hot), sum(len(v) for v in hot.values())))

print('\n--- 样例 6 ---')
for r, n in res[:6]:
    print('#%d 卷%d 碎片 %d 行' % (r['id'], r['resource_id'], n))
    print('   %r' % (r['stem'] or '')[:160])

print('\n--- 命中最多的卷 top 8 ---')
for rid, ids in sorted(byres.items(), key=lambda x: -len(x[1]))[:8]:
    print('  卷%d：%d 题' % (rid, len(ids)))

with open(OUT, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f)
    w.writerow(['题id', '卷id', 'seq', '碎片行数', '题干前 160 字'])
    for r, n in res:
        w.writerow([r['id'], r['resource_id'], r['seq'], n, (r['stem'] or '')[:160]])
print('清单 ->', OUT)
c.close()
