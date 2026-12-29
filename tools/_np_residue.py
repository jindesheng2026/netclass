# -*- coding: utf-8 -*-
import sqlite3, sys
sys.stdout.reconfigure(encoding="utf-8")
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
print("有题的 notpaper 卷:", c.execute("SELECT COUNT(DISTINCT r.id) FROM resources r JOIN questions q ON q.resource_id=r.id WHERE r.parse_status='notpaper'").fetchone()[0])
print("残题总数:", c.execute("SELECT COUNT(q.id) FROM resources r JOIN questions q ON q.resource_id=r.id WHERE r.parse_status='notpaper'").fetchone()[0])
print("其中 pickable=1:", c.execute("SELECT COUNT(q.id) FROM resources r JOIN questions q ON q.resource_id=r.id WHERE r.parse_status='notpaper' AND q.pickable=1").fetchone()[0])
print("卷均题数:", c.execute("SELECT ROUND(AVG(n),2) FROM (SELECT COUNT(q.id) n FROM resources r JOIN questions q ON q.resource_id=r.id WHERE r.parse_status='notpaper' GROUP BY r.id)").fetchone()[0])
for row in c.execute("SELECT r.id, substr(r.name,1,40), COUNT(q.id) n FROM resources r JOIN questions q ON q.resource_id=r.id WHERE r.parse_status='notpaper' GROUP BY r.id ORDER BY n DESC LIMIT 10"):
    print(row)
print("--- 抽样 3 条题干 ---")
for row in c.execute("SELECT q.id, substr(replace(q.stem,char(10),' '),1,70) FROM resources r JOIN questions q ON q.resource_id=r.id WHERE r.parse_status='notpaper' LIMIT 3"):
    print(row)
