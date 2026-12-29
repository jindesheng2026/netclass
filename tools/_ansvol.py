# -*- coding: utf-8 -*-
import sqlite3, collections
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
for rid in (24754, 24756):
    r = c.execute("select name, question_count, answer_count, path from resources where id=?", (rid,)).fetchone()
    print("\n== rid", rid, r[0][:50], "题", r[1], "答", r[2])
    qs = c.execute("select seq, qtype, substr(stem,1,42), answer from questions where resource_id=? order by seq", (rid,)).fetchall()
    for q in qs[:14]: print("   seq%s %s %r -> %r" % (q[0], q[1], q[2], (q[3] or "")[:20]))
