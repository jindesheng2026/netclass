import sqlite3
c=sqlite3.connect("data/app.db")
print([r[1] for r in c.execute("PRAGMA table_info(resources)")])
