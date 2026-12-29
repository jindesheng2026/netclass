import sqlite3
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=90); c.text_factory=str; cur=c.cursor()
print('is_calc 卷', cur.execute("select count(*) from resources where is_calc=1").fetchone()[0])
print('parse_status 分布')
for r in cur.execute("select coalesce(parse_status,'(空)'),count(*),sum(question_count>0) from resources where is_calc=1 group by 1 order by 2 desc"): print(r)
print('--- 待解析（无题且非parsed）')
for r in cur.execute("select coalesce(parse_status,'(空)'),ext,count(*) from resources where is_calc=1 and coalesce(question_count,0)=0 group by 1,2 order by 3 desc"): print(r)
print('--- parse_msg 取值样例')
for r in cur.execute("select coalesce(parse_status,''),coalesce(substr(parse_msg,1,60),''),count(*) from resources where is_calc=1 and coalesce(question_count,0)=0 group by 1,2 order by 3 desc limit 12"): print(r)
