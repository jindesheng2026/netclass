# -*- coding: utf-8 -*-
import sqlite3
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
q = lambda s: c.execute("select count(*) from questions where pickable=1 and stem like ?", (s,)).fetchone()[0]
a = q("%√(%"); b = q("%)/(%")
c2 = c.execute("select count(*) from questions where pickable=1 and stem like ? and stem like ?", ("%√(%", "%/(%")).fetchone()[0]
print("含 √( :", a)
print("含 )/( :", b)
print("两者都有:", c2)
print("并集约:", a + b - c2)
