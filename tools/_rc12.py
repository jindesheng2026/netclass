import sqlite3
c=sqlite3.connect(r"E:\jin\netclass\data\app.db")
q=lambda s: c.execute(s).fetchone()[0]
print("stem cm2:", q("select count(*) from questions where pickable=1 and stem like '%cm2%'"))
print("stem cm3:", q("select count(*) from questions where pickable=1 and stem like '%cm3%'"))
print("ana  cm2:", q("select count(*) from questions where pickable=1 and analysis like '%cm2%'"))
print("stem cm²:", q("select count(*) from questions where pickable=1 and stem like '%cm²%'"))
print("stem m³:", q("select count(*) from questions where pickable=1 and stem like '%m³%' or stem like '%m³%'"))
print("stem 米³:", q("select count(*) from questions where pickable=1 and stem like '%米³%'"))
