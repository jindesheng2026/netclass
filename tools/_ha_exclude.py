# -*- coding: utf-8 -*-
import sqlite3, json, datetime
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
c.execute("create temp table rb(id integer primary key)")
roll = list(dict.fromkeys(json.load(open(r"E:\jin\netclass\data\export\_ha_rollback_20261205.json"))["ids"]))
c.executemany("insert into rb values(?)", [(x,) for x in roll])
c.commit()
before = c.execute("select count(*) from questions where pickable=1").fetchone()[0]
n = c.execute("update questions set pickable=0 where id in (select id from rb)").rowcount
c.commit()
after = c.execute("select count(*) from questions where pickable=1").fetchone()[0]
print("排除 %d 条 | 池内 %d -> %d" % (n, before, after))
json.dump({"ids": roll, "ts": datetime.datetime.now().isoformat(), "action": "pickable=0"},
          open(r"E:\jin\netclass\data\export\_ha_excluded_20261205.json","w"), ensure_ascii=False)
