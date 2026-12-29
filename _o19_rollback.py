import sqlite3
c = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=900)
c.execute("PRAGMA busy_timeout=900000")
cur = c.cursor()
n = cur.execute("select count(*) from _o18_bak").fetchone()[0]
print("bak rows", n)
cur.execute("UPDATE questions SET stem=(SELECT b.old FROM _o18_bak b WHERE b.id=questions.id AND b.field='stem') WHERE id IN (SELECT id FROM _o18_bak WHERE field='stem')")
c.commit()
print("rolled back", n)
# 校验：逐条对比
bad = cur.execute("SELECT count(*) FROM questions q JOIN _o18_bak b ON b.id=q.id WHERE b.field='stem' AND q.stem<>b.old").fetchone()[0]
print("mismatch after rollback", bad)
