import sqlite3
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
tot, p0, p1 = c.execute("SELECT COUNT(*), SUM(pickable=0), SUM(pickable=1) FROM questions").fetchone()
print("总题 %d | pickable=0 %d | pickable=1 %d" % (tot, p0, p1))
print("txt_bad=1 且 pickable=1:", c.execute("SELECT COUNT(*) FROM questions WHERE txt_bad=1 AND pickable=1").fetchone()[0])
print("卷 47649 pickable=0:", c.execute("SELECT COUNT(*) FROM questions WHERE resource_id=47649 AND pickable=0").fetchone()[0])
