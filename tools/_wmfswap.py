import sqlite3
c=sqlite3.connect(r"E:\jin\netclass\data\app.db")
q="select count(*) from questions where pickable=1 and (stem like '%.wmf】%' or options like '%.wmf】%' or answer like '%.wmf】%' or analysis like '%.wmf】%')"
print("池内待切",c.execute(q).fetchone()[0])
c.execute("""update questions set
 stem=replace(stem,'.wmf】','.png】'),
 options=replace(options,'.wmf】','.png】'),
 answer=replace(answer,'.wmf】','.png】'),
 analysis=replace(analysis,'.wmf】','.png】')
 where pickable=1""")
c.commit()
print("切换后残留",c.execute(q).fetchone()[0])
print("全库剩余含 wmf 的题",c.execute("select count(*) from questions where stem like '%.wmf】%' or options like '%.wmf】%' or answer like '%.wmf】%' or analysis like '%.wmf】%'").fetchone()[0])
c.close()
