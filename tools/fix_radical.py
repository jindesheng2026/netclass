# -*- coding: utf-8 -*-
r"""fix_radical.py —— 根式/分数线条丢失（数字被空格拉开）出池

判据：题干含 化简/求值/二次根式/算术平方根/根号/开平方
     且出现「数字 空格 数字」（原应隔 + − × ÷ 或分数线）
     且无 √、无图
排除：化简比、脱式、竖式、口算、直接写得数、商为、余数、解：设
单题出池；卷内 >=3 题整卷出池（reason='qc:formula_lost'）。
默认 dry-run。
"""
import sqlite3, re, sys, csv

DB = r'E:\jin\netclass\data\app.db'
OUT = r'E:\jin\netclass\data\export\根式分数塌陷_20261205.csv'
APPLY = '--apply' in sys.argv

KW = re.compile(r'化简|求值|二次根式|算术平方根|根号|开平方')
BAD = re.compile(r'化简比|各比|下面各比|脱式|竖式|口算|直接写得数|比是|比值|商为|余数|解：设')
GAP = re.compile(r'\d\s{1,4}\d')

c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row
rows = list(c.execute(
    "select q.id,q.resource_id,q.seq,r.subject,q.stem from questions q "
    "join resources r on r.id=q.resource_id "
    "where q.pickable=1 and r.subject in ('数学','物理') "
    "and q.qtype in ('solve','fill','choice')"))

hits = []
for r in rows:
    s = r['stem'] or ''
    if len(s) < 12 or '√' in s or '【IMG' in s:
        continue
    if not KW.search(s) or BAD.search(s):
        continue
    if GAP.search(s):
        hits.append(r)

byres = {}
for r in hits:
    byres.setdefault(r['resource_id'], []).append(r['id'])
full = {k: v for k, v in byres.items() if len(v) >= 3}
print('命中 %d 题 / %d 卷；整卷 %d 卷（%d 题）'
      % (len(hits), len(byres), len(full), sum(len(v) for v in full.values())))

with open(OUT, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f)
    w.writerow(['题id', '卷id', 'seq', '题干前 150 字'])
    for r in hits:
        w.writerow([r['id'], r['resource_id'], r['seq'], (r['stem'] or '')[:150]])
print('清单 ->', OUT)

if not APPLY:
    print('dry-run。加 --apply 执行。')
    c.close(); sys.exit()

n = 0
for r in hits:
    c.execute('update questions set pickable=0 where id=?', (r['id'],))
    n += 1
for rid in full:
    c.execute("insert or replace into pool_block(rid,level,reason,added,note,active) "
              "values(?,?,?,datetime('now'),'根式分数塌陷',1)",
              (rid, 'Q', 'qc:formula_lost'))
    n += c.execute('update questions set pickable=0 where resource_id=?', (rid,)).rowcount
c.commit()
print('已处置 %d 题，整卷 %d 份' % (n, len(full)))
c.close()
