import sqlite3
c=sqlite3.connect(r"E:\jin\netclass\data\app.db")
q=lambda s: c.execute(s).fetchone()[0]
print("stem cm2:", q("select count(*) from questions where pickable=1 and stem like '%cm2%'"))
print("stem cm3:", q("select count(*) from questions where pickable=1 and stem like '%cm3%'"))
print("stem cm²:", q("select count(*) from questions where pickable=1 and stem like '%cm²%'"))
print("ana  cm2:", q("select count(*) from questions where pickable=1 and analysis like '%cm2%'"))
print("ana  cm²:", q("select count(*) from questions where pickable=1 and analysis like '%cm²%'"))
for r in c.execute("select id,resource_id,stem from questions where pickable=1 and stem like '%cm2%' limit 3"):
    print("#%d 卷%d %r"%(r[0],r[1],r[2][:120]))
