import sqlite3, json
con=sqlite3.connect(r"E:\jin\netclass\data\app.db"); con.row_factory=sqlite3.Row
r=con.execute("select options from questions where id=1740362").fetchone()
o=json.loads(r["options"])
print(type(o), len(o))
for i,v in enumerate(o):
    print(i, repr(v))
