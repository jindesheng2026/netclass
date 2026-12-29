# -*- coding: utf-8 -*-
import sys
sys.path.insert(0, r"E:\jin\netclass")
import db
with db.db() as c:
    c.execute("PRAGMA busy_timeout=900000")
    rows = c.execute("""select id, resource_id, seq, qtype, length(stem), substr(replace(stem,char(10),' / '),1,80), length(options), substr(answer,1,40)
        from questions where pickable=1 and stem like '%要点诠释%' order by id""").fetchall()
    print("池内 %d 条" % len(rows))
    for r in rows:
        t = tuple(r)
        print("#%-8s rid=%-7s seq=%-3s %-6s len=%-4s opt=%-3s" % (t[0], t[1], t[2], t[3], t[4], t[6]))
        print("    %s" % t[5])
        print("    ans=%r" % (t[7] or ""))
