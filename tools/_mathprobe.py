# -*- coding: utf-8 -*-
import re
src = open(r"E:\jin\netclass\app.py", encoding="utf-8").read()
for kw in ("frac", "sqrt", "mathify", "\\u221a", "radical"):
    print(kw, "->", src.count(kw))
css = open(r"E:\jin\netclass\static\css\app.css", encoding="utf-8").read()
for kw in ("frac", "sqrt", "rad"):
    print("css", kw, "->", css.count(kw))
import sqlite3
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
print("含 √( 的题", c.execute("select count(*) from questions where pickable=1 and stem like '%√(%'").fetchone()[0])
print("含 带分数 5(1)/(3) 形态", c.execute("select count(*) from questions where pickable=1 and stem like '%([0-9])/(%'").fetchone()[0])
rows = c.execute("select id,substr(stem,1,120) from questions where pickable=1 and stem like '%√(%' limit 5").fetchall()
for r in rows: print("  ", r[0], r[1].replace(chr(10)," / "))
