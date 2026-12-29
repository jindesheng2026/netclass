import sqlite3, sys
sys.stdout.reconfigure(encoding="utf-8")
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
print("题 %d 卷 %d 池 %d" % (c.execute("select count(*) from questions").fetchone()[0],
      c.execute("select count(*) from resources").fetchone()[0],
      c.execute("select count(*) from questions where pickable=1").fetchone()[0]))
print("池内缺答案:", c.execute("select count(*) from questions where pickable=1 and has_answer=0").fetchone()[0])
print("池内题数按科目:")
for s, n in c.execute("select r.subject,count(*) from questions q join resources r on r.id=q.resource_id where q.pickable=1 group by 1 order by 2 desc"):
    print("   %-3s %7d" % (s, n))
print("池内空卷:", c.execute("select count(*) from resources where question_count>0 and id not in (select distinct resource_id from questions where pickable=1)").fetchone()[0])
print("有题但池为0的卷:", c.execute("select count(*) from resources r where r.question_count>0 and not exists(select 1 from questions q where q.resource_id=r.id and q.pickable=1)").fetchone()[0])
