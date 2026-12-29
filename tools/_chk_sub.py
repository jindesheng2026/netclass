# -*- coding: utf-8 -*-
import sys, sqlite3
sys.stdout.reconfigure(encoding="utf-8")
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
print(c.execute("SELECT sub, COUNT(*) FROM questions WHERE sub IS NOT NULL AND sub<>'' GROUP BY sub").fetchall())
print(c.execute("SELECT id, sub, substr(stem,1,60) FROM questions WHERE sub<>'' LIMIT 3").fetchall())
