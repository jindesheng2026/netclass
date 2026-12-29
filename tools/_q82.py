import sqlite3
c=sqlite3.connect(r'E:\jin\netclass\data\app.db', timeout=60); c.text_factory=str; cur=c.cursor()
kw = """(r.name like '%计算训练%' or r.name like '%计算题%' or r.name like '%计算专项%' or r.name like '%口算%'
 or r.name like '%速算%' or r.name like '%脱式%' or r.name like '%竖式%' or r.name like '%计算练习%'
 or r.name like '%计算能力%' or r.name like '%简便计算%' or r.name like '%解方程练习%')"""
print('题/可挑/有答案', cur.execute(f"""select count(*), sum(case when q.pickable=1 then 1 else 0 end),
 sum(case when q.has_answer=1 and q.pickable=1 then 1 else 0 end)
 from questions q join resources r on r.id=q.resource_id where {kw}""").fetchone())
print('已解析卷的题量')
print(cur.execute(f"""select r.parse_status, count(distinct r.id), count(q.id), sum(case when q.pickable=1 then 1 else 0 end)
 from resources r left join questions q on q.resource_id=r.id where {kw} group by 1""").fetchall())
print('已解析且可挑的卷数', cur.execute(f"""select count(distinct r.id) from resources r join questions q on q.resource_id=r.id
 where {kw} and r.parse_status='parsed' and q.pickable=1""").fetchone()[0])
print('internal_only/教辅被压回', cur.execute(f"""select coalesce(r.internal_only,0), r.category, count(q.id)
 from resources r join questions q on q.resource_id=r.id where {kw} and q.pickable=0 group by 1,2 order by 3 desc limit 8""").fetchall())
