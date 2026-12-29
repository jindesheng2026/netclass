import sqlite3
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=120); c.text_factory=str; cur=c.cursor()
print('is_calc 状态')
for r in cur.execute("select coalesce(parse_status,''),count(*),sum(coalesce(question_count,0)>0) from resources where is_calc=1 group by 1 order by 2 desc"): print(r)
print('切片题样例')
for r in cur.execute("""select q.id,q.stem,q.answer,r.name from questions q join resources r on r.id=q.resource_id
 where r.is_calc=1 and q.qtype='solve' and q.stem like '计算：%' order by random() limit 8"""): print(r)
print('切片题数', cur.execute("select count(*) from questions where stem like '计算：%'").fetchone()[0])
