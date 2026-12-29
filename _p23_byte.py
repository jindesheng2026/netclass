import sqlite3
c = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=900)
a = c.execute("SELECT analysis FROM questions WHERE id=1879537").fetchone()[0]
i = a.find("故选")
print(repr(a[i:i+30]))
print([hex(ord(ch)) for ch in a[i:i+12]])
