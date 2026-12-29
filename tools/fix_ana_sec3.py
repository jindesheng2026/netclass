# -*- coding: utf-8 -*-
r"""fix_ana_sec3.py —— 解析中间被挤进来的分节标题（行内截断）

形态：整段没有换行，「…属于中等题.三、解答题：共70分…（一）必考题：共60分.17.设是公比…」
     后面那半截已经是下一题的内容，属于跨题串行。
处置：找最后一次出现「N、解答题/选择题/填空题/实验探究题」，若其后内容含「共N分」或
      「本题共N小题」或长度 < 60，则从那里截断。
"""
import sqlite3, re, sys, csv

DB = r'E:\jin\netclass\data\app.db'
OUT = r'E:\jin\netclass\data\export\解析分节标题_行内_20261205.csv'
APPLY = '--apply' in sys.argv

SEC = re.compile(r'[一二三四五六七八九十]+[、.．]\s*(?:解答题|选择题|填空题|实验探究题|计算题|作图题)')
SCORE = re.compile(r'共\s*\d+\s*分|本题共\s*\d+\s*小题|满分\s*\d+\s*分')

c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row
rows = list(c.execute(
    "select id,resource_id,seq,analysis from questions where pickable=1 and "
    "analysis like '%解答题%'"))
print('候选 %d' % len(rows))

plan = []
for r in rows:
    a = r['analysis'] or ''
    last = None
    for m in SEC.finditer(a):
        last = m
    if not last or last.start() < len(a) * 0.4:
        continue
    tail = a[last.start():]
    if not (SCORE.search(tail) or len(tail) < 60):
        continue
    head = a[:last.start()].rstrip()
    if len(re.sub(r'\s+', '', head)) < 15:
        continue
    plan.append((r, head, tail))

print('需截断 %d 题' % len(plan))
for r, h, t in plan[:6]:
    print('  #%d 卷%d' % (r['id'], r['resource_id']))
    print('    切点后:', repr(t[:80]))
    print('    保留尾:', repr(h[-60:]))

with open(OUT, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f)
    w.writerow(['题id', '卷id', 'seq', '切掉的尾部'])
    for r, h, t in plan:
        w.writerow([r['id'], r['resource_id'], r['seq'], t[:150]])
print('清单 ->', OUT)

if not APPLY:
    print('dry-run。加 --apply 执行。')
    c.close(); sys.exit()

for r, h, t in plan:
    c.execute('update questions set analysis=? where id=?', (h, r['id']))
c.commit()
print('已截断 %d 题' % len(plan))
c.close()
