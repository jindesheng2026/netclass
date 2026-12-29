import sqlite3
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=60); c.text_factory=str; cur=c.cursor()
print('池', cur.execute("select count(*),sum(has_answer) from questions where pickable=1").fetchone())
print('calc可挑', cur.execute("select count(*),sum(q.has_answer) from questions q join resources r on r.id=q.resource_id where r.is_calc=1 and q.pickable=1").fetchone())
print('切片写入', cur.execute("select count(*) from questions q join resources r on r.id=q.resource_id where r.is_calc=1 and q.qtype='solve' and q.stem like '计算：%' and length(q.stem)<60").fetchone())
print('切片卷', cur.execute("select count(distinct resource_id) from questions q join resources r on r.id=q.resource_id where r.is_calc=1 and q.qtype='solve' and q.stem like '计算：%'").fetchone())
print('dup卷', cur.execute("select count(*) from resources where is_calc=1 and coalesce(dup_of,'')<>''").fetchone())
print('有题卷', cur.execute("select count(*),sum(coalesce(question_count,0)>0) from resources where is_calc=1").fetchone())
