import sqlite3
c=sqlite3.connect(r'E:\jin\netclass\data\app.db', timeout=60); c.text_factory=str; cur=c.cursor()
print('category分布top20')
for r in cur.execute("select coalesce(category,'<null>'),count(*) from resources group by 1 order by 2 desc limit 20"): print(r)
print('计算训练相关分类')
for r in cur.execute("select category,count(*) from resources where category like '%计算%' group by 1"): print(r)
print('名字含计算训练/计算题')
for r in cur.execute("select count(*) from resources where name like '%计算训练%'"): print('name计算训练',r[0])
for r in cur.execute("select count(*) from resources where name like '%计算%'"): print('name含计算',r[0])
