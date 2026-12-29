# -*- coding: utf-8 -*-
import sqlite3

c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
print('TABLES:')
for r in c.execute("select name from sqlite_master where type='table' order by name"):
    print(' ', r[0])
print('\nquestions cols:')
for r in c.execute("PRAGMA table_info(questions)"):
    print(' ', r[1], r[2])
