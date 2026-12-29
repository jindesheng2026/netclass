# -*- coding: utf-8 -*-
r"""idx_check.py —— 看 questions/resources 现有索引"""
import sqlite3
c = sqlite3.connect(r'E:\jin\netclass\data\app.db')
for r in c.execute("select name, tbl_name, sql from sqlite_master where type='index'"):
    print(r[1], '|', r[0], '|', (r[2] or '')[:90])
c.close()
