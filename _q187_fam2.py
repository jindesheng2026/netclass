# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0, r"E:\jin\netclass")
import db
Z = re.compile(r"\n\s*\d{2,4}．")
with db.db() as c:
    c.execute("PRAGMA busy_timeout=900000")
    for qid in [1702564, 2094606, 2110604, 678642]:
        r = c.execute("select id, analysis from questions where id=?", (qid,)).fetchone()
        a = r[1] or ""
        m = Z.search(a)
        p = m.start() if m else a.find("考点")
        print("=" * 72)
        print("#%s  hit@%s  尾部%d字:" % (r[0], p, len(a) - p))
        print("  前:", repr(a[:p][-80:]))
        print("  后:", repr(a[p:p + 220]))
