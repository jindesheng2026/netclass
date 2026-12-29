import sys, sqlite3
sys.stdout.reconfigure(encoding="utf-8")
c = sqlite3.connect(r"data\app.db")
q=lambda s:c.execute(s).fetchone()[0]
print("question_fp 行数", q("select count(*) from question_fp"), "｜ 题目总数", q("select count(*) from questions"))
print("无答案题", q("select count(*) from questions where coalesce(has_answer,0)=0"))
print("无答案且有指纹", q("select count(*) from questions q where coalesce(q.has_answer,0)=0 and exists(select 1 from question_fp f where f.qid=q.id)"))
print("有答案且有指纹", q("select count(*) from questions q where q.has_answer=1 and exists(select 1 from question_fp f where f.qid=q.id)"))
