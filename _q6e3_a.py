# -*- coding: utf-8 -*-
import sys
sys.path.insert(0, r"E:\jin\netclass")
import db
with db.db() as c:
    c.execute("PRAGMA busy_timeout=900000")
    print("=== 库里含「规定符号」的行列式题 ===")
    for r in c.execute("select id,substr(stem,1,200) from questions where pickable=1 and stem like '%规定符号%' limit 8").fetchall():
        t = tuple(r)
        print("#%s  %r" % (t[0], (t[1] or "").replace("\n", " ⏎ ")))
    print()
    print("=== 库里含 |a b| 竖线 + 上下两行的行列式形态 ===")
    n = c.execute("select count(*) from questions where pickable=1 and stem like '%规定符号%'").fetchone()[0]
    print("总数:", n)
