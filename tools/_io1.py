import sqlite3
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=90); c.text_factory=str; cur=c.cursor()
print('is_calc & internal_only=1 卷', cur.execute("select count(*) from resources where is_calc=1 and coalesce(internal_only,0)=1").fetchone()[0])
print('其题数/带答案', cur.execute("select count(*),sum(has_answer),sum(pickable) from questions q join resources r on r.id=q.resource_id where r.is_calc=1 and coalesce(r.internal_only,0)=1").fetchone())
print('分学段', cur.execute("select stage,count(*) from resources where is_calc=1 and coalesce(internal_only,0)=1 group by 1").fetchall())
print('--- 名称样例（前 25）')
for r in cur.execute("select id,name,stage,grade,ext,question_count,answer_count,parse_status from resources where is_calc=1 and coalesce(internal_only,0)=1 limit 25"): print(r)
