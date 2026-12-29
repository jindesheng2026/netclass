# -*- coding: utf-8 -*-
import sqlite3
DB = r'E:\jin\netclass\data\app.db'
con = sqlite3.connect(DB)
con.row_factory = sqlite3.Row
con.execute('PRAGMA busy_timeout=180000')
rows = con.execute("""SELECT r.id rid, r.name, COUNT(*) c, AVG(length(q.stem)) a,
                             SUM(CASE WHEN length(q.stem)<20 THEN 1 ELSE 0 END) sn,
                             SUM(q.pickable) p
                      FROM resources r JOIN questions q ON q.resource_id=r.id
                      GROUP BY r.id HAVING a<25 AND c>=5""").fetchall()
print('题干平均 <25 字 且 ≥5 题的卷：', len(rows))
totq = sum(r['c'] for r in rows)
totp = sum(r['p'] or 0 for r in rows)
print('题合计 %d，其中 pickable=1 %d' % (totq, totp))
for r in sorted(rows, key=lambda x: -(x['p'] or 0))[:30]:
    print('  %s p=%d/%d avg=%.1f  %r' % (r['rid'], r['p'] or 0, r['c'], r['a'], r['name'][:50]))
