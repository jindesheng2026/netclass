import sqlite3, sys
sys.stdout.reconfigure(encoding="utf-8")
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
tot = c.execute("select count(*) from resources").fetchone()[0]
bad = c.execute("""select count(*) from resources r where COALESCE(r.answer_count,0) <> (select count(*) from questions q where q.resource_id=r.id and q.has_answer=1)""").fetchone()[0]
print("卷 %d，answer_count 与实际不符 %d 卷" % (tot, bad))
bad2 = c.execute("""select count(*) from resources r where COALESCE(r.question_count,0) <> (select count(*) from questions q where q.resource_id=r.id)""").fetchone()[0]
print("question_count 与实际不符 %d 卷" % bad2)
print("按 80%% 门槛统计:")
for label, cond in [(">=80%","1.0*answer_count/nullsafe>=0.8")]:
    pass
q = """select
  sum(case when question_count>0 and 1.0*COALESCE(answer_count,0)/question_count>=0.8 then 1 else 0 end),
  sum(case when question_count>0 and 1.0*COALESCE(answer_count,0)/question_count<0.8 then 1 else 0 end),
  sum(case when question_count=0 or question_count is null then 1 else 0 end)
  from resources"""
print("  达标卷/不达标卷/空卷:", c.execute(q).fetchone())
print("  达标卷题量:", c.execute("select sum(question_count) from resources where question_count>0 and 1.0*COALESCE(answer_count,0)/question_count>=0.8").fetchone()[0])
