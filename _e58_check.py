# -*- coding: utf-8 -*-
"""D436 核实：build_pickable 后池量与新规则差异来源"""
import sqlite3

DB = r"E:\jin\netclass\data\app.db"
con = sqlite3.connect(DB)
con.execute('PRAGMA busy_timeout=900000')
print('total', con.execute('select count(*) from questions').fetchone()[0])
print('pickable=1', con.execute('select count(*) from questions where pickable=1').fetchone()[0])
print('manual_block', con.execute('select count(*) from manual_block').fetchone()[0])
print('mb in pool', con.execute('select count(*) from questions q where pickable=1 and exists(select 1 from manual_block m where m.qid=q.id)').fetchone()[0])
print('examples:', con.execute('select id,pickable,txt_bad,resource_id,substr(stem,1,20) from questions where id in (13,32,141,165,178)').fetchall())
for q in (1912283, 1931523, 1912894, 1913027, 1918715, 1735042):
    print(q, con.execute('select pickable from questions where id=?', (q,)).fetchone())
print('txt_bad in pool', con.execute('select count(*) from questions where pickable=1 and txt_bad=1').fetchone()[0])
