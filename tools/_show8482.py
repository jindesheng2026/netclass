# -*- coding: utf-8 -*-
import sqlite3
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
r = c.execute("select stem from questions where id=1178482").fetchone()
print(repr(r[0]))
