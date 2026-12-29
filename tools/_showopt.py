# -*- coding: utf-8 -*-
import sqlite3, json
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
for qid in (1176808, 1176818, 1178471):
    r = c.execute("select id,seq,qtype,options,answer from questions where id=?", (qid,)).fetchone()
    print("#%s seq%s %s" % (r[0], r[1], r[2]))
    print("   options:", r[3])
    print("   answer:", r[4])
