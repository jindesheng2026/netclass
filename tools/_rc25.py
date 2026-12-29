import sqlite3,json
c=sqlite3.connect(r"E:\jin\netclass\data\app.db")
r=c.execute("select options,stem,pickable from questions where id=1287846").fetchone()
print("options:",r[0]); print("pick=",r[2])
q=lambda s:c.execute(s).fetchone()[0]
print("全库 （N）²/³ 残留:", q("select count(*) from questions where pickable=1 and (stem like '%）²%' or stem like '%）³%' or options like '%）²%' or options like '%）³%')"))
print("池内:", q("select count(*) from questions where pickable=1"))
