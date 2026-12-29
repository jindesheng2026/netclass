# -*- coding: utf-8 -*-
r"""fix_stem_foot.py —— 题干混入答案占位符 / 页脚章节

A 占位符：题干含「证明过程缺失」等 → 出池（题干残缺，答案在后面）
C 页脚：题干内出现独占一行的「页」+ 章节名/下一节标题 → 从「页」处截断
        截断后 <20 字或为空 → 出池
默认 dry-run。
"""
import sqlite3, re, sys, csv

DB = r'E:\jin\netclass\data\app.db'
OUT = r'E:\jin\netclass\data\export\题干混页脚_20261205.csv'
APPLY = '--apply' in sys.argv

ph_a = re.compile(r'证明过程缺失|过程缺失|答案缺失|解析缺失|证明缺失')
ph_c = re.compile(r'\n[ \t]*页[ \t]*\n[\s\S]*$')
SEC = re.compile(r'难点\s*\d+|专题\s*[一二三四五六七八九十\d]+|考点\s*\d+|模块\s*[一二三四五六七八九十\d]+|第[一二三四五六七八九十\d]+[章讲课]|题型[一二三四五六七八九十\d]+')

c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row
A, C = [], []
rows = c.execute("select id,resource_id,seq,stem from questions where pickable=1 and length(stem)>20")
for r in rows:
    s = r['stem'] or ''
    if ph_a.search(s):
        A.append([r, None])
        continue
    m = ph_c.search(s)
    if m:
        head = s[:m.start()].rstrip()
        tail = s[m.start():m.start() + 60]
        if len(head) < 20:
            C.append([r, None])
        elif SEC.search(tail):
            C.append([r, head])

print('A 占位符出池 %d 题' % len(A))
for r, _ in A[:4]:
    print('  #%d 卷%d' % (r['id'], r['resource_id']))
print('C 页脚 %d 题（其中出池 %d）' % (len(C), sum(1 for x in C if x[1] is None)))
for r, h in C[:8]:
    print('  #%d 卷%d %s' % (r['id'], r['resource_id'], '出池' if h is None else '截断'))
    print('    尾: %r' % ((r['stem'] or '')[-60:]))

with open(OUT, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f)
    w.writerow(['类别', '题id', '卷id', 'seq', '处置', '原题干', '新题干'])
    for r, _ in A:
        w.writerow(['A占位符', r['id'], r['resource_id'], r['seq'], '出池', r['stem'], ''])
    for r, h in C:
        w.writerow(['C页脚', r['id'], r['resource_id'], r['seq'], '出池' if h is None else '截断', r['stem'], h or ''])
print('清单 ->', OUT)

if not APPLY:
    print('dry-run。加 --apply 执行。')
    c.close(); sys.exit()

for r, _ in A:
    c.execute('update questions set pickable=0 where id=?', (r['id'],))
for r, h in C:
    if h is None:
        c.execute('update questions set pickable=0 where id=?', (r['id'],))
    else:
        c.execute('update questions set stem=? where id=?', (h, r['id']))
c.commit()
print('完成：出池 %d，截断 %d' % (len(A) + sum(1 for x in C if x[1] is None), sum(1 for x in C if x[1])))
c.close()
