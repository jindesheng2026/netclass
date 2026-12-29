import sqlite3
c=sqlite3.connect(r"E:\jin\netclass\data\app.db")
print("化学 sub 落库:", c.execute("SELECT q.sub,COUNT(*) FROM questions q JOIN resources r ON r.id=q.resource_id WHERE r.subject='化学' AND q.qtype='solve' GROUP BY 1 ORDER BY 2 DESC").fetchall())
print("化学 sub 按学段:", c.execute("SELECT r.stage, q.sub, COUNT(*) FROM questions q JOIN resources r ON r.id=q.resource_id WHERE r.subject='化学' AND q.qtype='solve' GROUP BY 1,2").fetchall())
