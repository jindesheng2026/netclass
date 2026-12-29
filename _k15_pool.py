# -*- coding: utf-8 -*-
import re
import sqlite3

c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
print('池量', c.execute('select count(*) from questions where pickable=1').fetchone()[0])
print('修复条数', c.execute('select (select count(*) from _d444_bak)+(select count(*) from _d444_b2_bak)').fetchone()[0])
rows = c.execute("select stem from questions where stem like '%|%'").fetchall()
one = [r[0] for r in rows if '\n' not in r[0] and len(re.findall(u'[|｜]', r[0])) >= 3]
print('剩余整表并一行', len(one))
print('示例', repr(one[0])[:90] if one else None)
