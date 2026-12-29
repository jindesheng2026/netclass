# -*- coding: utf-8 -*-
import sqlite3
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
for qid in (923985, 923986, 923990):
    r = c.execute("select id,seq,stem,answer from questions where id=?", (qid,)).fetchone()
    print("== qid", r[0], "seq", r[1])
    print("  stem:", repr(r[2]))
    print("  answer:", repr((r[3] or "")[:60]))
