import sqlite3, collections
c=sqlite3.connect(r'E:\jin\netclass\data\app.db', timeout=60); c.text_factory=str; cur=c.cursor()
rows=cur.execute("""select r.id, r.name, r.path, coalesce(r.grade,''), coalesce(r.category,''),
 count(q.id) from resources r join questions q on q.resource_id=r.id
 where coalesce(trim(r.subject),'')='' and q.pickable=0 and q.cond_reason='未标科目'
 group by r.id order by 6 desc""").fetchall()
print('有题被出池的卷', len(rows), '题', sum(r[5] for r in rows))
print('按类别', collections.Counter(r[4] for r in rows).most_common())
print('按年级', collections.Counter(r[3] for r in rows).most_common())
for r in rows[:12]: print('  ', r[0], '|', (r[1] or '')[:36], '|', (r[2] or '')[-55:], '|', r[3], r[4], r[5])
