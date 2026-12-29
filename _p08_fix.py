# -*- coding: utf-8 -*-
import sqlite3, json, datetime
DB = r"E:\jin\netclass\data\app.db"
c = sqlite3.connect(DB, timeout=900)
c.execute("PRAGMA busy_timeout=900000")
cur = c.cursor()
cur.execute("""CREATE TABLE IF NOT EXISTS _p07_bak(
    id INTEGER, field TEXT, old TEXT, new TEXT, ts TEXT)""")
qid = 2184979
old = cur.execute("SELECT options FROM questions WHERE id=?", (qid,)).fetchone()[0]
new = json.dumps([
    "(128π)/6 + 16√(3)",
    "(128π)/3 + 32√(3)",
    "(128π)/3 + 16√(3)",
    "(128π)/6 + 32√(3)",
], ensure_ascii=False)
ts = datetime.datetime.now().isoformat(timespec="seconds")
cur.execute("INSERT INTO _p07_bak(id,field,old,new,ts) VALUES(?,?,?,?,?)", (qid, "options", old, new, ts))
cur.execute("UPDATE questions SET options=? WHERE id=?", (new, qid))
c.commit()
print("OLD", old)
print("NEW", new)
# 复核
r = cur.execute("SELECT options,answer FROM questions WHERE id=?", (qid,)).fetchone()
print("CHECK", r[1], json.loads(r[0]))
c.close()
