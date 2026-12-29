# -*- coding: utf-8 -*-
import sqlite3
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
for qid, seq, stem, ans in c.execute("select id,seq,stem,answer from questions where resource_id=27078 order by seq limit 16"):
    print("=== seq%s qid%s" % (seq, qid))
    print("  ", (stem or "").replace(chr(10), " ⏎ ")[:220])
    print("   ANS:", (ans or "").replace(chr(10), " / ")[:80])
