import sqlite3, sys
sys.stdout.reconfigure(encoding="utf-8")
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
print("题 %d 卷 %d 池 %d 池内缺答案 %d" % (
  c.execute("select count(*) from questions").fetchone()[0],
  c.execute("select count(*) from resources").fetchone()[0],
  c.execute("select count(*) from questions where pickable=1").fetchone()[0],
  c.execute("select count(*) from questions where pickable=1 and has_answer=0").fetchone()[0]))
print("可组卷卷数:", c.execute("select count(distinct resource_id) from questions where pickable=1").fetchone()[0])
for s, n, m in c.execute("""select r.subject,count(*),sum(q.has_answer=0) from questions q join resources r on r.id=q.resource_id
   where q.pickable=1 group by r.subject order by 2 desc"""):
    print("   %-3s 池 %7d 其中缺答案 %5d" % (s, n, m or 0))
print("一题都没有的卷（question_count=0）:", c.execute("select count(*) from resources where question_count=0 or question_count is null").fetchone()[0])
