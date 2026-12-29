# -*- coding: utf-8 -*-
import sqlite3, json
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
c.execute("pragma temp_store = memory")
c.execute("create temp table rb(id integer primary key)")
roll = list(dict.fromkeys(json.load(open(r"E:\jin\netclass\data\export\_ha_rollback_20261205.json"))["ids"]))
c.executemany("insert into rb values(?)", [(x,) for x in roll]); c.commit()
r = c.execute("""select q.resource_id, count(*), 
  (select count(*) from questions q2 where q2.resource_id=q.resource_id and q2.pickable=1) tot
  from questions q join rb on q.id=rb.id group by q.resource_id""").fetchall()
hi = [(a,b,t) for a,b,t in r if t and b/t >= 1/3]
lo = [(a,b,t) for a,b,t in r if not (t and b/t >= 1/3)]
print("卷", len(r), "| 高占比卷", len(hi), "错挂题", sum(b for a,b,t in hi), "整卷题量", sum(t for a,b,t in hi))
print("| 低占比卷", len(lo), "错挂题", sum(b for a,b,t in lo))
print("高占比前8:", sorted(hi, key=lambda x:-(x[1]/x[2]))[:8])
json.dump({"hi": hi, "lo": lo}, open(r"E:\jin\netclass\data\export\_ha_dist.json","w"), ensure_ascii=False)
