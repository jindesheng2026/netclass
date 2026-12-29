import sqlite3
c=sqlite3.connect(r'E:\jin\netclass\data\app.db', timeout=60); c.text_factory=str; cur=c.cursor()
rows=cur.execute("""select coalesce(r.edition,'<NULL>'), count(*), count(distinct r.id)
 from questions q join resources r on r.id=q.resource_id
 where q.kp='勾股定理' and q.pickable=1 group by 1 order by 3 desc""").fetchall()
tot=0
for r in rows:
    print(r); tot+=r[2]
print('sum vols', tot)
