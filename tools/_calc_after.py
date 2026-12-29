import sqlite3
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=90); c.text_factory=str; cur=c.cursor()
for r in cur.execute("select coalesce(parse_status,''),count(*),sum(coalesce(question_count,0)>0) from resources where is_calc=1 group by 1 order by 2 desc"): print(r)
print('is_calc 题数', cur.execute("select count(*),sum(has_answer) from questions q join resources r on r.id=q.resource_id where r.is_calc=1").fetchone())
