# -*- coding: utf-8 -*-
r"""stage1_apply.py —— 纯答案卷整卷入闸 + 零散「解：」题单题剔除
用法: python tools\stage1_apply.py          (dry run)
      python tools\stage1_apply.py --apply  (执行)
"""
import sqlite3, re, sys, collections, csv, os

DB = r'E:\jin\netclass\data\app.db'
APPLY = '--apply' in sys.argv
RE_SOLVE = re.compile(r'^\s*(解|求证|证明|答)\s*[:：]')
RE_ANS_ONLY = re.compile(r'^\s*(解|答)\s*[:：]')   # 题干就是解题过程，不含求证/证明

c = sqlite3.connect(DB)
c.execute("PRAGMA cache_size=-200000")

res = {rid: (s or '', g or '', n or '') for rid, s, g, n in
       c.execute("select id, subject, grade, name from resources")}
blk = {rid for (rid,) in c.execute("select rid from pool_block where coalesce(active,1)=1")}

tot, hit = collections.Counter(), collections.Counter()
pool_q = []   # (qid, rid, seq, stem)
for qid, rid, seq, stem in c.execute("select id, resource_id, seq, stem from questions where pickable=1"):
    tot[rid] += 1
    if stem and RE_SOLVE.match(stem):
        hit[rid] += 1
        pool_q.append((qid, rid, seq, stem))

paper_block = []
for rid, n in hit.items():
    t = tot[rid]
    if t and n >= 5 and n / t >= 0.70 and rid not in blk:
        paper_block.append((rid, n, t))

q_kill = []
for qid, rid, seq, stem in pool_q:
    if rid in {r[0] for r in paper_block}:
        continue
    if RE_ANS_ONLY.match(stem):
        q_kill.append((qid, rid, seq, stem[:80].replace('\n', ' ')))

print('=== 整卷入闸候选 %d 卷（占比>=70%%，未在闸内）===' % len(paper_block))
for rid, n, t in sorted(paper_block, key=lambda r: -r[1]):
    s, g, nm = res.get(rid, ('', '', ''))
    print('  卷%-7d %3d/%-3d %s' % (rid, n, t, nm[:46]))

print('\n=== 单题剔除候选 %d 题 ===' % len(q_kill))
cnt = collections.Counter(r[1] for r in q_kill)
print('  涉及 %d 卷，top5: %s' % (len(cnt), cnt.most_common(5)))
for r in q_kill[:8]:
    print('   #%d 卷%d seq%d %s' % r)

if not APPLY:
    print('\n[dry run] 加 --apply 执行')
    sys.exit(0)

print('\n>>> 执行')
c.executemany("insert into pool_block(rid, level, reason, added, active, note) "
              "values(?, 'B', ?, datetime('now','localtime'), 1, ?)",
              [(rid, '题干为解答过程（纯答案卷）', 'stage1_20261205') for rid, n, t in paper_block])
c.executemany("update questions set pickable=0 where id=?", [(r[0],) for r in q_kill])
c.commit()

print('入闸 %d 卷，剔除 %d 题' % (len(paper_block), len(q_kill)))
n_pool = c.execute("select count(*) from questions where pickable=1").fetchone()[0]
print('剩余可见题 %d' % n_pool)

OUT = r'E:\jin\netclass\data\export\纯答案卷处置_20261205.csv'
with open(OUT, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow(['类型', 'id', 'seq', '题数/总题', '卷名'])
    for rid, n, t in paper_block:
        w.writerow(['整卷入闸', rid, '', '%d/%d' % (n, t), res.get(rid, ('', '', ''))[2]])
    for qid, rid, seq, st in q_kill:
        w.writerow(['单题剔除', qid, seq, rid, st])
print('清单:', OUT)
c.close()
