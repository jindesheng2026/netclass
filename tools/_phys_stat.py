# -*- coding: utf-8 -*-
import sys, sqlite3
sys.stdout.reconfigure(encoding="utf-8")
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
print("表:", [r[0] for r in c.execute("select name from sqlite_master where type='table'")])
print("resources 列:", [r[1] for r in c.execute("pragma table_info(resources)")])
print("qtype 分布:", c.execute("select qtype, count(*) from questions group by qtype").fetchall())
print("物理:", c.execute("select q.qtype, count(*) from questions q join resources r on q.resource_id=r.id where r.subject='物理' group by q.qtype").fetchall())
print("化学:", c.execute("select q.qtype, count(*) from questions q join resources r on q.resource_id=r.id where r.subject='化学' group by q.qtype").fetchall())
