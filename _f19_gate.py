# -*- coding: utf-8 -*-
import re
import sqlite3

con = sqlite3.connect(r"E:\jin\netclass\data\app.db")
cur = con.cursor()
pat = re.compile(u'（学生版）|（解析版）|👉')
n = tot = 0
for qid, stem, pk in cur.execute("select id,stem,pickable from questions where stem like '%（学生版）%' or stem like '%（解析版）%' or stem like '%👉%'"):
    if pk != 1:
        tot += 1
        continue
    if pat.search(stem[-40:]):
        n += 1
        if n <= 6:
            print(qid, repr(stem[-70:]))
print('在池且尾部或箭头命中', n, '出池行', tot)
con.close()
