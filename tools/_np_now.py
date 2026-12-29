# -*- coding: utf-8 -*-
import sqlite3, sys
sys.stdout.reconfigure(encoding="utf-8")
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
print(c.execute("SELECT parse_status,COUNT(*) FROM resources GROUP BY 1 ORDER BY 2 DESC").fetchall())
ids = [r[0] for r in c.execute("SELECT id FROM resources WHERE parse_status='notpaper' ORDER BY id")]
print("notpaper 卷数:", len(ids))
print(ids)
print("failed 里有题的吗:", c.execute("SELECT COUNT(*) FROM resources r JOIN questions q ON q.resource_id=r.id WHERE r.parse_status='failed'").fetchone()[0])
