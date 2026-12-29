import sqlite3
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
print([r[1] for r in c.execute("PRAGMA table_info(questions)")])
print("txt_bad=1:", c.execute("select count(*) from questions where txt_bad=1").fetchone()[0])
print("pickable=0:", c.execute("select count(*) from questions where pickable=0").fetchone()[0])
print("txt_reason 分布:", c.execute("select txt_reason, count(*) from questions where coalesce(txt_reason,'')<>'' group by txt_reason order by 2 desc limit 10").fetchall())
