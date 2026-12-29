# -*- coding: utf-8 -*-
import sqlite3
c = sqlite3.connect(r'E:\jin\netclass\data\app.db')
c.row_factory = sqlite3.Row
sql = """SELECT qtype, COUNT(*) n, SUM(pickable) inpool FROM questions
         WHERE (stem LIKE '%（）' OR stem LIKE '%()' OR stem LIKE '%（　）')
           AND (options IS NULL OR options='' OR options='[]')
         GROUP BY qtype ORDER BY n DESC"""
for r in c.execute(sql):
    print(r['qtype'], r['n'], 'inpool', r['inpool'])
