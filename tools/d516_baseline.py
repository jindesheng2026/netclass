# -*- coding: utf-8 -*-
import sqlite3
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
print("总:", c.execute("SELECT COUNT(*) FROM questions").fetchone()[0])
print("在池:", c.execute("SELECT COUNT(*) FROM questions WHERE pickable=1").fetchone()[0])
print("池外:", c.execute("SELECT COUNT(*) FROM questions WHERE pickable=0").fetchone()[0])
for r in c.execute("SELECT flag,sev,COUNT(*) FROM quality_flags WHERE source='d516' GROUP BY flag,sev"):
    print("flag", r[0], "sev", r[1], "n", r[2])
c.close()
