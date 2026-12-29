# -*- coding: utf-8 -*-
import sys
sys.path.insert(0, r"E:\jin\netclass")
import db
with db.db() as c:
    c.execute("PRAGMA busy_timeout=900000")
    for kw in ["要点诠释", "知识速记", "思维导图", "要点梳理", "知识清单"]:
        n = c.execute("select count(*) from questions where stem like ?", ("%" + kw + "%",)).fetchone()[0]
        np_ = c.execute("select count(*) from questions where stem like ? and pickable=1", ("%" + kw + "%",)).fetchone()[0]
        print("%-6s 总 %-6d 池内 %-6d" % (kw, n, np_))
