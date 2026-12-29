# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0, r"E:\jin\netclass")
import db
QNO = re.compile(r"\n?\s*(\d{1,4})[．.、]\s*(（\d{4}|【)[^）】]{0,40}[）】]")
with db.db() as c:
    c.execute("PRAGMA busy_timeout=900000")
    for qid in [1702549, 1702555, 1703155]:
        r = c.execute("select id, resource_id, stem, options, answer, analysis from questions where id=?", (qid,)).fetchone()
        t = tuple(r)
        m = QNO.search(t[2])
        print("=" * 72)
        print("#%s rid=%s  剥后 stem:" % (t[0], t[1]))
        print(repr(t[2][m.start():]))
        print("OPTIONS:", t[3])
        print("ANSWER:", repr(t[4]))
        print("ANALYSIS(150):", repr((t[5] or "")[:150]))
