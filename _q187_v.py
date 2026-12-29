# -*- coding: utf-8 -*-
import sys
sys.path.insert(0, r"E:\jin\netclass")
import db
with db.db() as c:
    c.execute("PRAGMA busy_timeout=900000")
    for qid in [1703155, 1703150]:
        r = c.execute("select id, stem, options, answer, analysis from questions where id=?", (qid,)).fetchone()
        t = tuple(r)
        print("=" * 72)
        print("#%s" % t[0])
        print("STEM:\n%s" % t[1])
        print("\nOPTIONS:", (t[2] or "")[:120])
        print("\nANSWER:", t[3])
        print("\nANALYSIS:\n%s" % t[4])
    print("\n=== B类抽验 ===&")
    for qid in [1872964, 2089362]:
        r = c.execute("select id, pickable, substr(stem,1,50) from questions where id=?", (qid,)).fetchone()
        print("#%s pickable=%s %r" % tuple(r) if False else "#%s pickable=%s %r" % (r[0], r[1], r[2]))
    print("\n池量:", c.execute("select count(*) from questions where pickable=1").fetchone()[0])
