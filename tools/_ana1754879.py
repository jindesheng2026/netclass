import sqlite3
con = sqlite3.connect(r"E:\jin\netclass\data\app.db"); con.row_factory = sqlite3.Row
r = con.execute("select analysis from questions where id=1754879").fetchone()
print(r['analysis'])
con.close()
