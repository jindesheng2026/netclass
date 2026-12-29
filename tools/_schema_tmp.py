import sqlite3
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
for t in ("questions", "question_fp"):
    r = c.execute("SELECT sql FROM sqlite_master WHERE name=?", (t,)).fetchone()
    print(r[0] if r else t + " 不存在")
    print("-" * 40)
