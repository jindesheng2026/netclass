# -*- coding: utf-8 -*-
import sys, sqlite3, json
sys.stdout.reconfigure(encoding="utf-8")
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
c.row_factory = sqlite3.Row
def q(sql, *a):
    return [dict(r) for r in c.execute(sql, a)]
print("表:", [r['name'] for r in q("select name from sqlite_master where type='table' order by name")])
print()
print("卷/题:", q("select (select count(*) from resources) res, (select count(*) from questions) q, (select count(*) from question_fp) fp, (select count(*) from exams) exams, (select count(*) from answers) ans")[0])
print("草稿残留:", q("select count(*) n from paper_drafts")[0]['n'])
print("悬空 answers(题不存在):", q("select count(*) n from answers a left join questions q on q.id=a.question_id where q.id is null")[0]['n'])
print("悬空 answers(考试不存在):", q("select count(*) n from answers a left join exams e on e.id=a.exam_id where e.id is null")[0]['n'])
print("卷计数不符 question_count:", q("select count(*) n from (select r.id from resources r join questions q on q.resource_id=r.id group by r.id having r.question_count<>count(q.id))")[0]['n'])
print("卷计数不符 answer_count:", q("select count(*) n from (select r.id from resources r join questions q on q.resource_id=r.id group by r.id having r.answer_count<>sum(q.has_answer))")[0]['n'])
print("ongoing 考试:", q("select count(*) n, min(created_at) oldest from exams where status='ongoing'")[0])
print("超 3 天未交卷:", q("select count(*) n from exams where status='ongoing' and created_at < datetime('now','-3 day','localtime')")[0]['n'])
print("homework 指向缺失考试:", q("select count(*) n from homework h left join exams e on e.id=h.exam_id where h.exam_id is not null and e.id is null")[0]['n'])
print("users:", q("select role, count(*) n, sum(approved) ap, sum(coalesce(disabled,0)) dis from users group by role"))
print("plans:", q("select status, count(*) n from plans group by status"))
print("plan_items:", q("select count(*) n from plan_items")[0]['n'] if q("select name from sqlite_master where name='plan_items'") else "无表")
print("topics表:", [r['name'] for r in q("select name from sqlite_master where type='table' and name like '%topic%'")])
print("calc 相关表:", [r['name'] for r in q("select name from sqlite_master where type='table' and (name like '%calc%' or name like '%make%')")])
print("mistakes 有错题学员:", q("select count(distinct user_id) n from answers where verdict='wrong'")[0]['n'])
