# -*- coding: utf-8 -*-
import sys
sys.path.insert(0, r"E:\jin\netclass")
import db
with db.db() as c:
    c.execute("PRAGMA busy_timeout=900000")
    for r in c.execute("select id,seq,qtype,stem,answer,pickable from questions where resource_id=732681 order by seq").fetchall():
        t = tuple(r)
        print("#%s seq%s %s p=%s" % (t[0], t[1], t[2], t[5]))
        print("   stem: %r" % ((t[3] or "")[:160].replace("\n", " / ")))
        print("   ans : %r" % ((t[4] or "")[:60].replace("\n", " / ")))
