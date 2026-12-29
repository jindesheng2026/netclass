# -*- coding: utf-8 -*-
import sys
sys.path.insert(0, r"E:\jin\netclass")
import db
with db.db() as c:
    c.execute("PRAGMA busy_timeout=900000")
    for qid in [1702549, 1702555]:
        r = c.execute("select id, analysis from questions where id=?", (qid,)).fetchone()
        print("=" * 72)
        print("#%s 全文:\n%s" % (r[0], r[1]))
