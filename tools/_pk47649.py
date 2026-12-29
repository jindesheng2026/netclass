import sqlite3
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
print("pickable=1 题数:", c.execute("SELECT COUNT(*) FROM questions WHERE resource_id=47649 AND pickable=1").fetchone()[0])
