import sqlite3
c=sqlite3.connect(r'E:\jin\netclass\data\app.db', timeout=60); c.text_factory=str; cur=c.cursor()
print(cur.execute("""select count(*), count(distinct q.resource_id), sum(case when q.has_answer=1 then 1 else 0 end)
 from questions q join resources r on r.id=q.resource_id
 where q.kp='勾股定理' and q.pickable=1 and coalesce(r.edition,'') in ('','未标注版本')""").fetchone())
