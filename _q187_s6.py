# -*- coding: utf-8 -*-
import sys
sys.path.insert(0, r"E:\jin\netclass")
import db
with db.db() as c:
    c.execute("PRAGMA busy_timeout=900000")
    rids = [x[0] for x in c.execute("select distinct resource_id from questions where stem like '%要点诠释%'").fetchall()]
    print("涉及卷:", len(rids))
    for rid in rids:
        r = c.execute("select id,name,ext,question_count,parse_status,parse_msg from resources where id=?", (rid,)).fetchone()
        t = tuple(r)
        tot = c.execute("select count(*) from questions where resource_id=?", (rid,)).fetchone()[0]
        pk = c.execute("select count(*) from questions where resource_id=? and pickable=1", (rid,)).fetchone()[0]
        print("rid=%-7s 题数=%-3s 池=%-3s %-10s %s" % (t[0], tot, pk, t[4], (t[1] or "")[:50]))
        print("      msg=%r" % ((t[5] or "")[:70]))
