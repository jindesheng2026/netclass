# -*- coding: utf-8 -*-
import sqlite3
con = sqlite3.connect(r"E:\jin\netclass\data\app.db")
con.row_factory = sqlite3.Row
print("--- 单指纹最多命中 Top10")
for r in con.execute("""select f.fp, count(*) c, min(q.stem) s from question_fp f join questions q on q.id=f.qid
 group by f.fp order by c desc limit 10"""):
    print("   %3d 题  %s" % (r['c'], (r['s'] or '').replace(chr(10),' ')[:70]))
print("\n--- 前 1000 个高频组覆盖多少题")
print("   ", con.execute("""select sum(c) from (select fp, count(*) c from question_fp group by fp order by c desc limit 1000)""").fetchone()[0])
print("\n--- 题干含「正确的是」且同题干的组")
print("   ", con.execute("""select count(*) from (select f.fp, count(*) c from question_fp f join questions q on q.id=f.qid
 where q.stem like '%正确的是%' group by f.fp having c>1)""").fetchone()[0], "组")
con.close()
