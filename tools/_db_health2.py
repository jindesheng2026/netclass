# -*- coding: utf-8 -*-
import sys, sqlite3, json
sys.stdout.reconfigure(encoding="utf-8")
c = sqlite3.connect(r"E:\jin\netclass\data\app.db"); c.row_factory = sqlite3.Row
def q(sql, *a): return [dict(r) for r in c.execute(sql, a)]
print("== 草稿 ==")
for r in q("select d.id,d.user_id,u.name,d.title,d.grade,d.subject,d.created_at,length(d.question_ids) L from paper_drafts d left join users u on u.id=d.user_id order by d.id"):
    print(r)
print("\n== ongoing 考试 ==")
for r in q("select e.id,e.user_id,u.name,e.title,e.created_at,e.duration,e.total_score from exams e left join users u on u.id=e.user_id where e.status='ongoing' order by e.id"):
    print(r)
print("\n== 悬空 answers 分布 ==")
for r in q("select e.id eid, e.status, count(*) n from answers a join exams e on e.id=a.exam_id left join questions q on q.id=a.question_id where q.id is null group by e.id"):
    print(r)
