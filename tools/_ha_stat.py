# -*- coding: utf-8 -*-
import sqlite3, time
t=time.time()
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
print("池内题:", c.execute("select count(*) from questions where pickable=1").fetchone()[0])
print("池内有答案题:", c.execute("select count(*) from questions where pickable=1 and has_answer=1").fetchone()[0])
r = c.execute("""select count(*) from (
  select q.resource_id from questions q join resources r2 on q.resource_id=r2.id
  where q.pickable=1 and r2.subject in ('数学','物理','化学')
  group by q.resource_id having sum(case when q.has_answer=0 then 1 else 0 end)=0)""").fetchone()[0]
print("数理化整卷可出卷:", r)
print("耗时 %.1fs" % (time.time()-t))
