# -*- coding: utf-8 -*-
import sys
sys.path.insert(0, r"E:\jin\netclass")
import db
with db.db() as c:
    c.execute("PRAGMA busy_timeout=900000")
    print("=== 本卷 5 题详情 ===")
    for r in c.execute("select id,seq,qtype,stem,answer,pickable from questions where resource_id=732681 order by seq").fetchall():
        t = tuple(r)
        print("#%s seq%s %s p=%s" % (t[0], t[1], t[2], t[5]))
        print("   stem: %r" % ((t[3] or "")[:160].replace("\n", " ⏎ ")))
        print("   ans : %r" % ((t[4] or "")[:60].replace("\n", " ⏎ ")))
    print()
    print("=== 同类卷（知识点/单元复习/题型突破类讲义） ===")
    rows = c.execute("""select r.id,r.name,r.question_count,r.answer_count,r.parse_status,
       (select count(*) from questions q where q.resource_id=r.id and q.pickable=1) as pk
       from resources r where (r.name like '%知识点%' or r.name like '%单元复习%' or r.name like '%题型突破%' or r.name like '%知识速记%')
       order by pk asc limit 30""").fetchall()
    print("命中卷数:", len(rows))
    for r in rows:
        t = tuple(r)
        print("  rid=%-8s 入库%-4s 池内%-4s %s" % (t[0], t[2], t[5], t[1][:52]))
    tot = c.execute("""select count(*) from resources r where (r.name like '%知识点%' or r.name like '%单元复习%' or r.name like '%题型突破%')""").fetchone()[0]
    print("\n总命中卷:", tot)
