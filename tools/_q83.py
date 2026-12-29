import sqlite3
c=sqlite3.connect(r'E:\jin\netclass\data\app.db', timeout=60); c.text_factory=str; cur=c.cursor()
rows=cur.execute("""select count(*), sum(case when question_count>0 then 1 else 0 end), sum(question_count), sum(answer_count)
 from resources where is_calc=1 and name not like '%答案%'""").fetchone()
print('页面将显示卷数/有题卷/题数/答案数', rows)
print('按学段', cur.execute("select stage,count(*) from resources where is_calc=1 group by 1").fetchall())
print('初中分组样例', cur.execute("select grade,count(*) from resources where is_calc=1 and stage='初中' group by 1").fetchall())
print('待解析', cur.execute("select count(*) from resources where is_calc=1 and dup_of is null and parse_status in ('pending','failed')").fetchone()[0])
