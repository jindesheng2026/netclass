# -*- coding: utf-8 -*-
import re
import sqlite3
import importlib.util
spec = importlib.util.spec_from_file_location('m', r'E:\jin\netclass\_f12_strip7.py')
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

con = sqlite3.connect(r"E:\jin\netclass\data\app.db")
con.row_factory = sqlite3.Row
cur = con.cursor()
rows = cur.execute("select id,stem from questions where stem like '%（学生版）%' or stem like '%（解析版）%'").fetchall()
n = 0
for r in rows:
    s = r['stem']
    mm = list(re.finditer(m.MARK, s))
    if not mm:
        continue
    i = mm[-1]
    pre = s[max(0, i.start() - 20):i.end()]
    n += 1
    if n <= 22:
        print('#%s ...%s' % (r['id'], pre.replace('\n', '⏎')))
print('残余', n)
con.close()
