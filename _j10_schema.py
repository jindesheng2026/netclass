# -*- coding: utf-8 -*-
import sqlite3

c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
print(c.execute("select sql from sqlite_master where name='manual_block'").fetchone()[0])
print(c.execute('select * from manual_block limit 3').fetchall())
print('count', c.execute('select count(*) from manual_block').fetchone()[0])
