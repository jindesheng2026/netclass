import sqlite3
c = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=900)
c.execute("PRAGMA busy_timeout=900000")
names = [r[0] for r in c.execute("select name, type from sqlite_master where type in ('table','view') order by name")]
print(len(names))
for n in names:
    print(n)
