# -*- coding: utf-8 -*-
import sys
sys.path.insert(0, r"E:\jin\netclass")
import db
with db.db() as c:
    c.execute("PRAGMA busy_timeout=900000")
    print("池量:", c.execute("select count(*) from questions where pickable=1").fetchone()[0])
    for t in ["_q187_bak", "_q187_out_bak", "_q187anl_bak", "_q187anl2_bak"]:
        n = c.execute("select count(*) from %s" % t).fetchone()[0]
        print("%-14s %d" % (t, n))
    print("\n残留检查（含要点诠释且池内）:", c.execute("select count(*) from questions where pickable=1 and stem like '%要点诠释%'").fetchone()[0])
    print("残留检查（analysis 含考点N、且池内）:", c.execute("select count(*) from questions where pickable=1 and analysis like '%考点%'").fetchone()[0])
