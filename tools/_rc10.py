import sqlite3
c=sqlite3.connect(r"E:\jin\netclass\data\app.db")
q=lambda s: c.execute(s).fetchone()[0]
print("残留 cm2/cm3:", q("select count(*) from questions where pickable=1 and (stem like '%cm2%' or stem like '%cm3%' or stem like '%dm3%' or stem like '%m3，%' or stem like '%m2，%')"))
print("含 cm²:", q("select count(*) from questions where pickable=1 and stem like '%cm²%'"))
