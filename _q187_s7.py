# -*- coding: utf-8 -*-
import sys
sys.path.insert(0, r"E:\jin\netclass")
import db
with db.db() as c:
    c.execute("PRAGMA busy_timeout=900000")
    print("=== 公式定理图表类卷 ===")
    rows = c.execute("""select r.id, r.name, r.question_count,
       (select count(*) from questions q where q.resource_id=r.id) tot,
       (select count(*) from questions q where q.resource_id=r.id and q.pickable=1) pk,
       (select count(*) from questions q where q.resource_id=r.id and q.options<>'[]') withopt
       from resources r where r.name like '%公式、定理、结论图表%' or r.name like '%知识清单%' or r.name like '%知识讲解%' or r.name like '%知识复习要点%'
       order by r.id""").fetchall()
    print("卷数:", len(rows))
    for r in rows:
        t = tuple(r)
        print("  rid=%-7s 题=%-4s 池=%-4s 有选项=%-3s %s" % (t[0], t[3], t[4], t[5], (t[1] or "")[:56]))
