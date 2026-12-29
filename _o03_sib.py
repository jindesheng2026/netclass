# -*- coding: utf-8 -*-
import sqlite3
DB = r"E:\jin\netclass\data\app.db"
c = sqlite3.connect(DB, timeout=900)
c.execute("PRAGMA busy_timeout=900000")
cur = c.cursor()
key = "正五边形ABCDE的外接圆的切线"
rows = cur.execute("SELECT q.id,q.resource_id,q.seq,q.qtype,q.stem,q.answer,q.pickable,q.is_final,r.name FROM questions q LEFT JOIN resources r ON r.id=q.resource_id WHERE q.stem LIKE ? LIMIT 40", ("%"+key+"%",)).fetchall()
print("rows", len(rows))
for r in rows:
    print("=" * 40)
    print(r[0], "rid", r[1], "seq", r[2], r[3], "ans", repr(r[5]), "pick", r[6], "final", r[7], r[8])
    print(repr(r[4]))
