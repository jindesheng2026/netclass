import sqlite3
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=120); c.text_factory=str; cur=c.cursor()
print('is_calc 状态')
for r in cur.execute("select coalesce(parse_status,''),count(*),sum(coalesce(question_count,0)>0) from resources where is_calc=1 group by 1 order by 2 desc"): print(r)
print('切片题数', cur.execute("select count(*) from questions where stem like '计算：%' and qtype='solve'").fetchone()[0])
print('样例')
for r in cur.execute("""select q.stem,q.answer from questions q where q.stem like '计算：%' and (q.stem like '%*%' or q.stem like '%/%') limit 10"""): print(r)
print('can pick', cur.execute("select count(*) from questions q join resources r on r.id=q.resource_id where r.is_calc=1 and q.pickable=1").fetchone()[0])
print('with answer', cur.execute("select count(*) from questions q join resources r on r.id=q.resource_id where r.is_calc=1 and q.pickable=1 and q.has_answer=1").fetchone()[0])
