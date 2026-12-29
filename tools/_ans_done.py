# -*- coding: utf-8 -*-
import sys, sqlite3
sys.stdout.reconfigure(encoding="utf-8")
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
rows = c.execute("""select a.exam_id, a.verdict, a.auto_score, a.final_score, q.score, substr(coalesce(q.points,''),1,60)
from answers a join exams e on a.exam_id=e.id join questions q on a.question_id=q.id
where e.status='done' order by a.exam_id, a.id""").fetchall()
print(len(rows))
for r in rows[:40]: print(r)
