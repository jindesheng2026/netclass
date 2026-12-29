import sqlite3
c = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=900)
for rid in (732706, 56817):
    r = c.execute("SELECT id,name,path FROM resources WHERE id=?", (rid,)).fetchone()
    print(rid, r[1])
    print(r[2])
