# -*- coding: utf-8 -*-
r"""scan_frac2.py —— 代数式被抽成空位（分数线/根号/括号是矢量，文本层只剩碎片）

真正的形态：
  先化简，再求值： ，其中 x 为分式方程 的根．      ← 「： ，」中间空了
  先化简： ，再从﹣2，﹣1，0，1，2 中选择…           ← 同上
  先化简代数式 ，再从 2，﹣2，1，﹣1 四个数中选择…  ← 「式 ，」
判据（任一）：H1 化简/求值 后 12 字内出现「：」紧跟「，」
             H2 化简…式 后紧跟「，」再跟 其中/再从/然后
             H3 出现「原式」且题干含空位标记「 ，」≥1
再要求至少 1 行碎片行（长度≤20、只有数字运算符字母），排除纯口算卷。
"""
import sqlite3, re, csv

DB = r'E:\jin\netclass\data\app.db'
OUT = r'E:\jin\netclass\data\export\代数式空位_20261205.csv'

H1 = re.compile(r'(?:化简|求值)[^。；\n]{0,14}?[：:]\s*[，,]')
H2 = re.compile(r'化简[^。；\n]{0,8}?[，,]\s*(?:其中|再从|然后|再选)')
H3 = re.compile(r'原式[^。；\n]{0,6}?[，,]\s*(?:其中|再从|然后)')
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
    if len(s) < 15:
        continue
    if not (H1.search(s) or H2.search(s) or H3.search(s)):
        continue
    lines = [x.strip() for x in s.split('\n') if x.strip()]
    frag = [x for x in lines
            if len(x) <= 20 and FRAG.match(x) and OP.search(x)
            and not re.search(r'[\u4e00-\u9fa5]', x)]
    res.append((r, len(frag)))

print('代数式空位候选 %d 题' % len(res))
byres = {}
for r, n in res:
    byres.setdefault(r['resource_id'], []).append(r['id'])
print('  涉及卷 %d 份；单卷 ≥3 题 %d 份（%d 题）'
      % (len(byres), sum(1 for v in byres.values() if len(v) >= 3),
         sum(len(v) for v in byres.values() if len(v) >= 3)))

print('\n--- 样例 10 ---')
for r, n in res[:10]:
    print('#%d 卷%d 碎片 %d' % (r['id'], r['resource_id'], n))
    print('   %r' % (r['stem'] or '')[:150])

print('\n--- 热门卷 top 6 ---')
for rid, ids in sorted(byres.items(), key=lambda x: -len(x[1]))[:6]:
    print('  卷%d：%d 题' % (rid, len(ids)))

with open(OUT, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f)
    w.writerow(['题id', '卷id', 'seq', '碎片行数', '题干前 160 字'])
    for r, n in res:
        w.writerow([r['id'], r['resource_id'], r['seq'], n, (r['stem'] or '')[:160]])
print('清单 ->', OUT)
c.close()
