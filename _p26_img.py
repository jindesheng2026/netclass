import sqlite3, json
c = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=900)
r = c.execute("SELECT images, analysis FROM questions WHERE id=1875820").fetchone()
print("IMAGES", r[0])
print("ANA tail", repr(r[1][-140:]))
