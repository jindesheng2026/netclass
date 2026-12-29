import sqlite3
c = sqlite3.connect(r'E:\jin\netclass\data\app.db')
print(', '.join(r[0] for r in c.execute("select name from sqlite_master where type='table' order by name")))
