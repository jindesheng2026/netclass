import sqlite3
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
for r in c.execute("select name, sql from sqlite_master where name in ('answers','exams')"):
    print(r[0]); print(r[1]); print()
