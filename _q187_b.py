# -*- coding: utf-8 -*-
import sys
sys.path.insert(0, r"E:\jin\netclass")
import db
with db.db() as c:
    c.execute("PRAGMA busy_timeout=900000")
    rows = c.execute("select id,seq,qtype,length(stem),substr(stem,1,60),pickable from questions where resource_id=732681 order by seq").fetchall()
    print("共 %d 题" % len(rows))
    for r in rows:
        t = tuple(r)
        print("#%-8s seq=%-3s %-7s len=%-4s p=%s  %r" % (t[0], t[1], t[2], t[3], t[5], t[4]))
