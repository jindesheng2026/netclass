# -*- coding: utf-8 -*-
import sys, sqlite3
sys.stdout.reconfigure(encoding="utf-8")
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
print("answers verdict:", c.execute("select verdict, count(*) from answers group by verdict").fetchall())
print("done exams:", c.execute("select id, user_id, score, total_score from exams where status='done'").fetchall())
print("有 points 的题:", c.execute("select count(*) from questions where points is not null and points not in ('','[]')").fetchone()[0])
