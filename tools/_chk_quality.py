# -*- coding: utf-8 -*-
import sqlite3
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
for rid in (732087, 731873):
    print("=" * 18, "rid", rid)
    for qid, seq, stem in c.execute("select id,seq,substr(stem,1,200) from questions where resource_id=? and pickable=1 order by seq limit 3", (rid,)):
        print(" seq%s | %s" % (seq, (stem or "").replace(chr(10), " ⏎ ")))
