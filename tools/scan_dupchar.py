# -*- coding: utf-8 -*-
r"""scan_dupchar.py —— 全库扫「逐字重复」型污染（滥用字间距导致一字符重复 3+ 次）

并行两路：
 A. 关键词：瑾言教育资料库 / 公众号 / 学生版 等页脚
 B. 通用：连续 3 个以上相同汉字（排除数字、空格、常见标点）
"""
import sqlite3, re, csv, os

DB = r'E:\jin\netclass\data\app.db'
OUT = r'E:\jin\netclass\data\export\逐字重复_20261205.csv'

REP = re.compile(r'([^\s\d\W])\1{2,}', re.U)

c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row

print('=== A. 关键词命中按卷统计 ===')
for kw in ('瑾言', '公众号', '学生版', '教师版'):
    rows = c.execute("select resource_id, count(*) n from questions "
                     "where stem like ? or options like ? or analysis like ? group by resource_id "
                     "order by n desc", ('%'+kw+'%',)*3).fetchall()
    tot = sum(r['n'] for r in rows)
    print('  %-6s 题 %6d / 卷 %4d   top: %s' % (kw, tot, len(rows),
          [(r['resource_id'], r['n']) for r in rows[:5]]))

print('\n=== B. 逐字重复（3+）全库扫描 ===')
c2 = sqlite3.connect(DB)
cur = c2.execute("select id, resource_id, seq, stem, options from questions where stem is not null")
hits = []
batch = 0
for qid, rid, seq, stem, opts in cur:
    batch += 1
    m = REP.search(stem or '')
    if not m:
        continue
    hits.append((qid, rid, seq, m.group(0), (stem or '')[:160].replace('\n', ' ')))
print('  扫 %d 题，命中 %d 题' % (batch, len(hits)))

byres = {}
for qid, rid, seq, tok, _ in hits:
    byres.setdefault(rid, []).append((qid, seq, tok))
print('  涉及卷数:', len(byres))

# 池内题数
inpool = 0
for rid in byres:
    n = c.execute("select count(*) from questions where resource_id=? and pickable=1", (rid,)).fetchone()[0]
    byres[rid].append(('_pool', n))

print('\n  top 20 卷（重复题数 / 池内题数）：')
top = sorted(((rid, len([x for x in v if x[0] != '_pool']), v[-1][1]) for rid, v in byres.items()),
             key=lambda x: -x[1])[:20]
for rid, n, p in top:
    nm = c.execute("select name,grade,subject from resources where id=?", (rid,)).fetchone()
    print('   卷%-8d 重复%3d 池内%3d  %s' % (rid, n, p, (nm['name'][:44] if nm else '?')))

os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow(['题id', '卷id', 'seq', '重复片段', '题干头'])
    for qid, rid, seq, tok, head in hits:
        w.writerow([qid, rid, seq, tok, head])
print('\n清单已写:', OUT, len(hits), '行')
c.close(); c2.close()
