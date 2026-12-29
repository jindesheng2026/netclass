# -*- coding: utf-8 -*-
import sqlite3, sys
sys.stdout.reconfigure(encoding="utf-8")
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
c.row_factory = sqlite3.Row
print("状态分布:", [tuple(r) for r in c.execute("SELECT parse_status,COUNT(*) FROM resources GROUP BY 1 ORDER BY 2 DESC")])
print("题总数:", c.execute("SELECT COUNT(*) FROM questions").fetchone()[0])
print("failed 里还有题:", c.execute("SELECT COUNT(*) FROM resources r JOIN questions q ON q.resource_id=r.id WHERE r.parse_status='failed'").fetchone()[0])
print("可抽且带答案:", c.execute("SELECT COUNT(*) FROM questions WHERE pickable=1 AND has_answer=1").fetchone()[0])
r = c.execute("SELECT question_count,answer_count,parse_status FROM resources WHERE id=6192").fetchone()
print("卷6192:", tuple(r), "库内题:", c.execute("SELECT COUNT(*) FROM questions WHERE resource_id=6192").fetchone()[0],
      "有答案:", c.execute("SELECT COUNT(*) FROM questions WHERE resource_id=6192 AND has_answer=1").fetchone()[0])
