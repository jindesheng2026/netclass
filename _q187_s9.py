# -*- coding: utf-8 -*-
import sys
sys.path.insert(0, r"E:\jin\netclass")
import db
with db.db() as c:
    c.execute("PRAGMA busy_timeout=900000")
    for qid in [1304257, 1702549, 1703312, 2180730]:
        r = c.execute("select id, stem, options, answer, analysis from questions where id=?", (qid,)).fetchone()
        t = tuple(r)
        print("=" * 70)
        print("#%s" % t[0])
        print("STEM全文:\n%s" % (t[1] or ""))
        print("\nOPTIONS: %s" % (t[2] or ""))
        print("\nANSWER: %r" % (t[3] or ""))
        print("\nANALYSIS(120): %r" % ((t[4] or "")[:120]))
