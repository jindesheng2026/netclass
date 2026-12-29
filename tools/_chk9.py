import sqlite3
c=sqlite3.connect(r"E:\jin\netclass\data\app.db")
print("池内题:", c.execute("select count(*) from questions where pickable=1").fetchone()[0])
print("卷737843 剩可出池题:", c.execute("select count(*) from questions where resource_id=737843 and pickable=1").fetchone()[0])
print("闸内卷:", c.execute("select count(*) from pool_block where coalesce(active,1)=1").fetchone()[0])
print("formula_lost 闸:", c.execute("select count(*) from pool_block where reason='qc:formula_lost' and coalesce(active,1)=1").fetchone()[0])
