import sqlite3
c=sqlite3.connect(r'E:\jin\netclass\data\app.db', timeout=60); c.text_factory=str; cur=c.cursor()
kw = """(name like '%计算训练%' or name like '%计算题%' or name like '%计算专项%' or name like '%口算%'
 or name like '%速算%' or name like '%脱式%' or name like '%竖式%' or name like '%计算练习%'
 or name like '%计算能力%' or name like '%简便计算%' or name like '%解方程练习%')"""
print('候选卷', cur.execute(f"select count(*) from resources where {kw}").fetchone()[0])
print('按category', cur.execute(f"select coalesce(category,'<null>'),count(*) from resources where {kw} group by 1 order by 2 desc").fetchall())
print('按学科', cur.execute(f"select coalesce(subject,'<null>'),count(*) from resources where {kw} group by 1 order by 2 desc").fetchall())
print('按学段', cur.execute(f"select coalesce(stage,'<null>'),count(*) from resources where {kw} group by 1 order by 2 desc").fetchall())
print('解析状态', cur.execute(f"select parse_status,count(*) from resources where {kw} group by 1").fetchall())
print('题数(pickable) 合计', cur.execute(f"""select count(*), sum(case when q.pickable=1 then 1 else 0 end), sum(case when q.has_answer=1 and q.pickable=1 then 1 else 0 end)
 from questions q join resources r on r.id=q.resource_id where {('r.'+kw.replace('(name','(r.name'))}""").fetchone())
print('样例')
for r in cur.execute(f"select id,name,category,subject,stage,grade,question_count,answer_count,parse_status from resources where {kw} limit 12"): print(r)
