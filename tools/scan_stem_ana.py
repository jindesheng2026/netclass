# -*- coding: utf-8 -*-
r"""scan_stem_ana.py —— 题干混入答案/解析 全库扫描

三类：
A 显式占位符：题干含「证明过程缺失 / 过程缺失 / 答案缺失 / 解析缺失」
B 题干与解析长重叠：解析里 ≥30 字的片段原封不动出现在题干里（去空白后比对）
C 页脚混入：题干末出现「页」独占一行 + 难点/专题/考点/模块/第N讲 章节名

输出 CSV，不修改数据。
"""
import sqlite3, re, csv, sys, json

DB = r'E:\jin\netclass\data\app.db'
OUT = r'E:\jin\netclass\data\export\题干混答案_20261205.csv'
ONLY = sys.argv[1] if len(sys.argv) > 1 else 'all'

ph_a = re.compile(r'证明过程缺失|过程缺失|答案缺失|解析缺失|证明缺失')
ph_c = re.compile(r'\n\s*页\s*\n[^\n]{2,30}(?:难点|专题|考点|模块|题型|讲|练)')
ph_c2 = re.compile(r'\n\s*页\s*\n\s*\n?[^\n]{0,25}(?:难点|专题|考点|模块)\s*\d+')
WS = re.compile(r'\s+')

A, B, C = [], [], []

c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row
rows = c.execute(
    "select q.id,q.resource_id,q.seq,q.qtype,q.stem,q.analysis from questions q "
    "where q.pickable=1 and q.qtype in ('solve','fill','choice') "
    "and length(q.stem)>20")
n = 0
for r in rows:
    n += 1
    s = r['stem'] or ''
    a = r['analysis'] or ''
    if ph_a.search(s):
        A.append((r, 'ph'))
    if ph_c.search(s) or ph_c2.search(s):
        C.append((r, 'footer'))
    if len(a) >= 80 and len(a) <= 4000 and len(s) >= 80:
        ns = WS.sub('', s)
        na = WS.sub('', a)
        best = 0
        hit = ''
        for i in range(0, len(na) - 30, 12):
            w = na[i:i + 30]
            if w in ns:
                best = 30
                hit = w
                # 尝试向右延伸
                j = 30
                while i + j < len(na) and i + j < len(na) and na[i:i + j + 1] in ns:
                    j += 1
                best, hit = j, na[i:i + 34]
                break
        if best >= 30:
            B.append((r, hit))

print('扫描 %d 题' % n)
print('A 占位符 %d 题' % len(A))
print('B 题干-解析重叠>=30字 %d 题 / %d 卷' % (len(B), len(set(x[0]['resource_id'] for x in B))))
print('C 页脚 %d 题 / %d 卷' % (len(C), len(set(x[0]['resource_id'] for x in C))))

for tag, lst in (('A', A), ('B', B), ('C', C)):
    print('\n--- %s 样例 ---' % tag)
    for r, hit in lst[:5]:
        print('  #%d 卷%d %s' % (r['id'], r['resource_id'], r['qtype']))
        print('    重叠: %r' % hit[:60])

with open(OUT, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f)
    w.writerow(['类别', '题id', '卷id', 'seq', '题型', '命中片段', '题干前 200 字'])
    for tag, lst in (('A占位符', A), ('B题干含解析', B), ('C页脚', C)):
        for r, hit in lst:
            w.writerow([tag, r['id'], r['resource_id'], r['seq'], r['qtype'],
                        hit[:120], (r['stem'] or '')[:200].replace('\n', '\\n')])
print('\n清单 ->', OUT)
c.close()
