# -*- coding: utf-8 -*-
"""答案段漏抓勘察：卷内有答案段但题目全/多数无答案"""
import sqlite3, sys
sys.stdout.reconfigure(encoding="utf-8")
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
c.row_factory = sqlite3.Row
print("resources 列:", [r[1] for r in c.execute("PRAGMA table_info(resources)")])
print()
print("questions 列:", [r[1] for r in c.execute("PRAGMA table_info(questions)")])
print()
print("按科目：卷数 / 题数 / 无答案题 / 无答案占比")
for row in c.execute("""
SELECT r.subject,
       COUNT(DISTINCT r.id) papers,
       COUNT(q.id) qn,
       SUM(CASE WHEN q.has_answer=0 THEN 1 ELSE 0 END) na,
       ROUND(100.0*SUM(CASE WHEN q.has_answer=0 THEN 1 ELSE 0 END)/COUNT(q.id),1) pct
FROM resources r JOIN questions q ON q.resource_id=r.id
WHERE r.parse_status IN ('parsed','noanswer','visual')
GROUP BY 1 ORDER BY na DESC"""):
    print(f"  {row['subject'] or '(空)':6} {row['papers']:7} {row['qn']:8} {row['na']:8} {row['pct']:5}%")
