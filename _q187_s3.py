# -*- coding: utf-8 -*-
import sys
sys.path.insert(0, r"E:\jin\netclass")
import db
with db.db() as c:
    c.execute("PRAGMA busy_timeout=900000")
    rows = c.execute("""select id, qtype, length(stem), substr(replace(stem,char(10),' / '),1,90), length(options), substr(answer,1,30)
        from questions where (stem like '%要点诠释%' or stem like '%思维导图%' or stem like '%知识清单%') and pickable=1
        order by length(stem)""").fetchall()
    print("池内合计:", len(rows))
    for r in rows[:25]:
        t = tuple(r)
        print("#%-8s %-6s len=%-4s opt=%-3s | %s" % (t[0], t[1], t[2], t[4], t[3]))
        print("       ans=%r" % (t[5] or ""))
