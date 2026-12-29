# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    print('stem含^', c.execute("select count(*) from questions where pickable=1 and stem like '%^%'").fetchone()[0])
    print('stem含^{', c.execute("select count(*) from questions where pickable=1 and stem like '%^{%'").fetchone()[0])
    for r in c.execute("select id,substr(stem,1,90) from questions where pickable=1 and stem like '%^{%' limit 6").fetchall():
        print(r[0],r[1])
    print('--- 多字符Unicode上标 抽样 ---')
    for r in c.execute("select id,substr(stem,1,90) from questions where pickable=1 and (stem like '%⁽%' or stem like '%⁴%') limit 5").fetchall():
        print(r[0],r[1])
