# -*- coding: utf-8 -*-
import sys, json
sys.path.insert(0, r"E:\jin\netclass")
import db

with db.db() as c:
    c.execute("PRAGMA busy_timeout=900000")
    for qid in [2133111, 2143492, 2256648, 2259476]:
        r = c.execute("select id, resource_id, qtype, options, answer, stem, images from questions where id=?", (qid,)).fetchone()
        t = tuple(r)
        print("=" * 72)
        print("#%s rid=%s qtype=%s answer=%r" % (t[0], t[1], t[2], t[4]))
        print("options:", (t[3] or "")[:200])
        print("images :", (t[6] or "")[:160])
        print("stem   :", (t[5] or "")[-160:].replace("\n", " / "))
