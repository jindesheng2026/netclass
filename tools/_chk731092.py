# -*- coding: utf-8 -*-
import sqlite3
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
for rid in (731092, 45478):
    print("=" * 20, "rid", rid)
    for qid, seq, stem in c.execute("select id,seq,substr(stem,1,180) from questions where resource_id=? and pickable=1 order by seq limit 4", (rid,)):
        print(" seq%-3s qid%-8s %s" % (seq, qid, (stem or "").replace(chr(10), " ⏎ ")))
