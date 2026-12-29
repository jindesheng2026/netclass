# -*- coding: utf-8 -*-
import sys, sqlite3
sys.path.insert(0, r"E:\jin\netclass")
import pick_rules
c = pick_rules.cond()
con = sqlite3.connect(r"E:\jin\netclass\data\app.db")
n = con.execute("select count(*) from questions q join resources r on r.id=q.resource_id where (%s)" % c).fetchone()[0]
cur = con.execute("select count(*) from questions where pickable=1").fetchone()[0]
print("按新规则合格题：", n)
print("当前 pickable=1：", cur)
print("差值（回填可增加）：", n - cur)
con.close()
