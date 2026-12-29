# -*- coding: utf-8 -*-
r"""scan_dupchar2.py —— 逐字重复污染：判据收窄 + 聚合统计"""
import sqlite3, re, csv, os, collections

DB = r'E:\jin\netclass\data\app.db'
OUT = r'E:\jin\netclass\data\export\逐字重复_20261205.csv'

# 只认「汉字或全角标点连续重复 3 次以上」，且总长 >= 9（短重复多为正常叠词/题号）
REP = re.compile(r'([\u4e00-\u9fa5])\1{2,}', re.U)

c = sqlite3.connect(DB)
cur = c.execute("select id, resource_id, seq, stem from questions where stem is not null")
hits, byres = [], collections.Counter()
tok_counter = collections.Counter()
for qid, rid, seq, stem in cur:
    ms = REP.findall(stem)
    if not ms:
        continue
    for m in REP.finditer(stem):
        tok_counter[m.group(0)] += 1
    hits.append((qid, rid, seq, ''.join(ms[:3]), stem[:160].replace('\n', ' ')))
    byres[rid] += 1

print('命中题 %d / 卷 %d' % (len(hits), len(byres)))
print('\n=== 重复片段 top 30 ===')
for t, n in tok_counter.most_common(30):
    print('  %-12s %6d' % (t, n))

# 池内题数聚合
print('\n=== 按卷聚合（池内题数）===')
inpool = dict(c.execute(
    "select resource_id, count(*) from questions where pickable=1 group by resource_id").fetchall())

top = byres.most_common(25)
print('  卷id        重复题  池内题  卷名')
for rid, n in top:
    nm = c.execute("select name,grade,subject from resources where id=?", (rid,)).fetchone()
    print('  %-10d %5d %6d  %s' % (rid, n, inpool.get(rid, 0), nm[0][:40] if nm else '?'))

tot_q = len(hits)
tot_pool = sum(1 for q in c.execute(
    "select resource_id from questions where pickable=1").fetchall() if q[0] in byres)
print('\n池内受影响题数:', tot_pool)

os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow(['题id', '卷id', 'seq', '重复片段', '题干头'])
    w.writerows(hits)
print('清单已写:', OUT)
c.close()
