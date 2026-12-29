import sqlite3
c=sqlite3.connect(r"E:\jin\netclass\data\app.db")
q=lambda s: c.execute(s).fetchone()[0]
print("池内:", q("select count(*) from questions where pickable=1"))
print("可出卷:", q("select count(*) from questions where pickable=1 and has_answer=1"))
print("qc:formula_lost 卷:", q("select count(*) from pool_block where coalesce(active,1)=1 and reason='qc:formula_lost'"))
