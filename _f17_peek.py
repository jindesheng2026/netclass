# -*- coding: utf-8 -*-
import sqlite3
import json

c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
r = c.execute("select id,options from questions where options like '%（学生版）%' limit 5").fetchall()
for x in r:
    print(x[0], repr(x[1][:110]))
    try:
        print('  json ok:', len(json.loads(x[1])))
    except Exception as e:
        print('  json fail:', e)
