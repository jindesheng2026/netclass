import sqlite3
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=120); cur=c.cursor()
cur.execute("""update resources set internal_only=0 where is_calc=1 and category='教辅' and internal_only=1 and coalesce(answer_count,0)>=1""")
print('放开卷数',cur.rowcount)
c.commit()
for r in cur.execute("select id,name,answer_count,internal_only from resources where id in (34052,34930)"): print(r)
