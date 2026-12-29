import sqlite3
c=sqlite3.connect(r"E:\jin\netclass\data\app.db")
print("化学 solve sub:", c.execute("SELECT IFNULL(q.sub,'(未分)'),COUNT(*) FROM questions q JOIN resources r ON r.id=q.resource_id WHERE r.subject='化学' AND q.qtype='solve' GROUP BY 1 ORDER BY 2 DESC").fetchall())
print("初中可用:", c.execute("SELECT q.sub,COUNT(*) FROM questions q JOIN resources r ON r.id=q.resource_id WHERE r.subject='化学' AND q.qtype='solve' AND r.stage='初中' AND q.sub IS NOT NULL GROUP BY 1").fetchall())
print("物理对比:", c.execute("SELECT q.sub,COUNT(*) FROM questions q JOIN resources r ON r.id=q.resource_id WHERE r.subject='物理' AND q.qtype='solve' AND q.sub IS NOT NULL GROUP BY 1").fetchall())
