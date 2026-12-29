# -*- coding: utf-8 -*-
r"""qc_fix_failed.py —— 历史上 status='failed' 但题还在池里的卷，按新规则清出池
用法: python tools\qc_fix_failed.py          # 只看
      python tools\qc_fix_failed.py --apply
"""
import sqlite3, sys
DB = r'E:\jin\netclass\data\app.db'
APPLY = '--apply' in sys.argv
c = sqlite3.connect(DB)
rows = c.execute("""
select r.id, r.name, count(*) n, coalesce(sum(q.pickable),0) pk
from questions q join resources r on r.id=q.resource_id
where r.parse_status='failed' and q.pickable=1
  and coalesce(trim(r.dup_of),'')=''
  and not exists(select 1 from pool_block pb where pb.rid=r.id and coalesce(pb.active,1)=1)
group by r.id order by pk desc""").fetchall()
print('解析失败但仍在池里的卷：%d 卷 / %d 题' % (len(rows), sum(x[3] for x in rows)))
for x in rows[:10]:
    print('  %-7d %2d题  %s' % (x[0], x[3], (x[1] or '')[:44]))
if APPLY:
    for rid, _, _, _ in rows:
        c.execute("insert or ignore into pool_block(rid, level, reason, added, active, note) "
                  "values(?,?,?,datetime('now','localtime'),1,?)", (rid, 'Q', 'qc:parsefailed', '解析失败'))
        c.execute("update questions set pickable=0 where resource_id=?", (rid,))
    c.commit()
    print('\n已处理 %d 卷' % len(rows))
else:
    print('\n[预演] 加 --apply 执行')
c.close()
