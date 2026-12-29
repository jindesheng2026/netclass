import sqlite3
c=sqlite3.connect(r'E:\jin\netclass\data\app.db', timeout=60); c.text_factory=str; cur=c.cursor()
print('题', cur.execute("select count(*) from questions where kp='勾股定理' and pickable=1").fetchone()[0])
print('卷', cur.execute("select count(distinct resource_id) from questions where kp='勾股定理' and pickable=1").fetchone()[0])
print('有答案', cur.execute("select count(*) from questions where kp='勾股定理' and pickable=1 and has_answer=1").fetchone()[0])
print('三版', cur.execute("""select count(*), count(distinct q.resource_id), sum(case when q.has_answer=1 then 1 else 0 end)
 from questions q join resources r on r.id=q.resource_id where q.kp='勾股定理' and q.pickable=1
 and r.edition in ('北师大版','人教版','华师大版')""").fetchone())
