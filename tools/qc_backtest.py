# -*- coding: utf-8 -*-
r"""qc_backtest.py —— 一条 SQL 跑回测，看新质检判据会挡掉多少现有可出卷卷"""
import sqlite3, csv, sys
sys.path.insert(0, r'E:\jin\netclass\tools')
from qc import TH_FFFD, TH_SHORT, TH_MIX, TH_OPTS

DB = r'E:\jin\netclass\data\app.db'
c = sqlite3.connect(DB)
c.execute('PRAGMA temp_store=MEMORY')

SQL = """
select r.id, r.name,
       count(*) n,
       sum(case when instr(q.stem, char(65533))>0 then 1 else 0 end) fffd,
       sum(case when length(trim(coalesce(q.stem,'')) )<8 then 1 else 0 end) shortq,
       sum(coalesce(q.opts_bad,0)) opts,
       sum(case when (instr(q.stem,'A.')>0 or instr(q.stem,'A．')>0)
                  and (instr(q.stem,'B.')>0 or instr(q.stem,'B．')>0)
                  and (instr(q.stem,'C.')>0 or instr(q.stem,'C．')>0) then 1 else 0 end) mix
from questions q join resources r on r.id=q.resource_id
where q.pickable=1
  and coalesce(trim(r.dup_of),'')=''
  and coalesce(trim(r.stage),'') in ('小学','初中')
  and not exists(select 1 from pool_block pb where pb.rid=r.id and coalesce(pb.active,1)=1)
group by r.id
"""
rows = c.execute(SQL).fetchall()
print('回测对象：池内可出卷、未进闸 %d 卷' % len(rows))

hit = {'fffd': [], 'mixopt': [], 'opts': [], 'short': []}
for rid, name, n, fffd, shortq, opts, mix in rows:
    fffd, shortq, opts, mix = fffd or 0, shortq or 0, opts or 0, mix or 0
    if fffd / n > TH_FFFD:
        hit['fffd'].append((rid, n, fffd, name))
    elif mix / n > TH_MIX:
        hit['mixopt'].append((rid, n, mix, name))
    elif n >= 4 and opts / n > TH_OPTS:
        hit['opts'].append((rid, n, opts, name))
    elif shortq / n > TH_SHORT:
        hit['short'].append((rid, n, shortq, name))

tot = 0
for k in ('fffd', 'mixopt', 'opts', 'short'):
    v = hit[k]
    tot += len(v)
    print('  %-7s 会挡 %5d 卷 / %6d 题   %s' % (
        k, len(v), sum(x[1] for x in v),
        '；'.join('%d(%d)' % (x[0], x[2]) for x in v[:4])))
print('合计会挡 %d 卷 / %d 题（占 %.2f%%）' % (tot, sum(x[1] for k in hit for x in hit[k]),
                                      100.0 * tot / max(1, len(rows))))

out = r'E:\jin\netclass\data\export\质检回测_20261205.csv'
with open(out, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f)
    w.writerow(['卷id', '卷名', '命中项', '题数', '命中题数'])
    for k in ('fffd', 'mixopt', 'opts', 'short'):
        for rid, n, m, name in sorted(hit[k], key=lambda x: -x[1])[:3000]:
            w.writerow([rid, (name or '')[:60], k, n, m])
print('明细(前3000) -> %s' % out)
c.close()
