import sqlite3
c=sqlite3.connect(r'E:\jin\netclass\data\app.db', timeout=60); c.text_factory=str; cur=c.cursor()
print('-- kp=勾股定理 按学科')
for r in cur.execute("""select r.subject, count(*) from questions q join resources r on r.id=q.resource_id
 where q.kp='勾股定理' and q.pickable=1 group by 1 order by 2 desc"""): print('  ', r)
print('-- 有答案合计', cur.execute("select count(*) from questions where kp='勾股定理' and pickable=1 and has_answer=1").fetchone()[0])
print('-- 抽样 8 题')
for r in cur.execute("""select q.id, r.edition, r.subject, q.qtype, substr(q.stem,1,70) from questions q join resources r on r.id=q.resource_id
 where q.kp='勾股定理' and q.pickable=1 and r.edition in ('北师大版','人教版','华师大版') limit 8"""): print('  ', r)
print('-- 误判抽查：题干含「勾股」但不像勾股题（长度<25）')
for r in cur.execute("""select q.id, substr(q.stem,1,50) from questions q where q.kp='勾股定理' and length(q.stem)<25 limit 6"""): print('  ', r)
