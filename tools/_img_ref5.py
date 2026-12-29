# -*- coding: utf-8 -*-
import sys, sqlite3, re
sys.stdout.reconfigure(encoding="utf-8")
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
rows = c.execute("SELECT id, stem FROM questions WHERE stem LIKE '%.emf%' LIMIT 6").fetchall()
for i, s in rows:
    m = re.findall(r'[^\s，。；、（）]{0,24}\.emf', s)
    print(i, m[:3])
rows = c.execute("SELECT id, stem FROM questions WHERE stem LIKE '%.tiff%' LIMIT 4").fetchall()
for i, s in rows:
    m = re.findall(r'[^\s，。；、（）]{0,24}\.tiff', s)
    print(i, m[:3])
