# -*- coding: utf-8 -*-
r"""stage1_pure.py —— 找「题干是解答开头」占比高的纯答案卷（dry run，不动库）"""
import sqlite3, re, collections

DB = r'E:\jin\netclass\data\app.db'
RE_SOLVE = re.compile(r'^\s*(解|求证|证明|答)\s*[:：]')

c = sqlite3.connect(DB)
res = {rid: (s or '', g or '', n or '') for rid, s, g, n in
       c.execute("select id, subject, grade, name from resources")}
blk = {rid for (rid,) in c.execute("select rid from pool_block where coalesce(active,1)=1")}

tot = collections.Counter()
hit = collections.Counter()
for rid, stem in c.execute("select resource_id, stem from questions where pickable=1"):
    tot[rid] += 1
    if stem and RE_SOLVE.match(stem):
        hit[rid] += 1

rows = []
for rid, n in hit.items():
    t = tot[rid]
    if t and n >= 5 and n / t >= 0.40:
        s, g, nm = res.get(rid, ('', '', ''))
        rows.append((rid, n, t, 100.0 * n / t, s, g, nm, rid in blk))
rows.sort(key=lambda r: -r[1])

print('候选纯答案卷（命中>=5 且占比>=40%%）：%d 卷，共 %d 题' % (len(rows), sum(r[1] for r in rows)))
print('其中已在闸内：%d 卷' % sum(1 for r in rows if r[7]))
print()
for rid, n, t, p, s, g, nm, inb in rows[:60]:
    print('  卷%-7d %3d/%-3d %5.1f%%  %-4s %-5s %s%s'
          % (rid, n, t, p, s, g, nm[:40], '  [已在闸]' if inb else ''))
print()
print('未在闸内的卷 id：')
print(','.join(str(r[0]) for r in rows if not r[7]))
c.close()
