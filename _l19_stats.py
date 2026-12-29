# -*- coding: utf-8 -*-
import sqlite3

c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
for t in ('_d445_bak', '_d445_b2_bak', '_d445b_bak'):
    print(t, c.execute("select count(*), count(distinct id) from %s" % t).fetchone())
u = c.execute("select count(*) from (select id from _d445_bak union select id from _d445_b2_bak "
              "union select id from _d445b_bak)").fetchone()[0]
print('涉及不重复题数', u)
print('池量', c.execute("select count(*) from questions where pickable=1").fetchone()[0])
print('全库', c.execute("select count(*) from questions").fetchone()[0])
print('manual_block', c.execute("select count(*) from manual_block").fetchone()[0])
