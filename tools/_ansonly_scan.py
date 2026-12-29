# -*- coding: utf-8 -*-
import sqlite3
DB = r'E:\jin\netclass\data\app.db'
con = sqlite3.connect(DB)
con.row_factory = sqlite3.Row
con.execute('PRAGMA busy_timeout=180000')
sql = """SELECT r.id rid, r.name, COUNT(*) c, AVG(length(q.stem)) a, SUM(q.pickable) p
         FROM resources r JOIN questions q ON q.resource_id=r.id
         WHERE r.name LIKE '%答案%'
           AND r.name NOT LIKE '%试卷%' AND r.name NOT LIKE '%试题%'
           AND r.name NOT LIKE '%真题%' AND r.name NOT LIKE '%含答案%'
         GROUP BY r.id HAVING a<30 AND c>=5
         ORDER BY p DESC"""
rows = con.execute(sql).fetchall()
print('纯答案卷候选 %d 卷，题 %d，池内 %d' % (len(rows), sum(r['c'] for r in rows), sum(r['p'] or 0 for r in rows)))
for r in rows[:40]:
    print('  %s p=%d/%d avg=%.1f  %r' % (r['rid'], r['p'] or 0, r['c'], r['a'], r['name'][:60]))
