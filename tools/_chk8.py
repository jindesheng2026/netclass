import sqlite3
c=sqlite3.connect(r"E:\jin\netclass\data\app.db")
print()
print("noanswer 总数:", c.execute("select count(*) from resources where parse_status='noanswer'").fetchone()[0])
print("  其中名称含『考试版』:", c.execute("select count(*) from resources where parse_status='noanswer' and name like '%考试版%'").fetchone()[0])
print("  已标 src_noans:", c.execute("select count(*) from resources where src_noans=1").fetchone()[0])
print("池内 noanswer 卷:", c.execute("select count(distinct resource_id) from questions q join resources r on r.id=q.resource_id where q.pickable=1 and r.parse_status='noanswer'").fetchone()[0])
print("池内 noanswer 题:", c.execute("select count(*) from questions q join resources r on r.id=q.resource_id where q.pickable=1 and r.parse_status='noanswer'").fetchone()[0])
