# -*- coding: utf-8 -*-
import sys
sys.path.insert(0, r"E:\jin\netclass")
import db
with db.db() as c:
    c.execute("PRAGMA busy_timeout=900000")
    rows = c.execute("""select r.id, r.name, r.question_count,
       (select count(*) from questions q where q.resource_id=r.id and q.pickable=1) pk
       from resources r where r.name like '%单元复习%' or r.name like '%题型突破%'
       order by pk asc""").fetchall()
    print("命中卷:", len(rows))
    for r in rows[:40]:
        t = tuple(r)
        print("  rid=%-8s 入库%-4s 池内%-4s %s" % (t[0], t[2], t[3], t[1][:56]))
