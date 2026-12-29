import sqlite3, sys, time
sys.stdout.reconfigure(encoding="utf-8")
c = sqlite3.connect(r"E:\jin\netclass\data\app.db"); cur = c.cursor(); t0 = time.time()
cur.execute("create temp table _ag as select resource_id, count(*) n, sum(has_answer=1) a from questions group by resource_id")
print("聚合成 %.0fs" % (time.time()-t0))
print("answer_count 不符:", cur.execute("select count(*) from resources r left join _ag g on g.resource_id=r.id where COALESCE(r.answer_count,0)<>COALESCE(g.a,0)").fetchone()[0])
print("question_count 不符:", cur.execute("select count(*) from resources r left join _ag g on g.resource_id=r.id where COALESCE(r.question_count,0)<>COALESCE(g.n,0)").fetchone()[0])
for th in (0.8, 0.7, 0.9):
    ok, bad, empty, qok = cur.execute("""select
      sum(case when COALESCE(g.n,0)>0 and 1.0*COALESCE(g.a,0)/g.n>=? then 1 else 0 end),
      sum(case when COALESCE(g.n,0)>0 and 1.0*COALESCE(g.a,0)/g.n<? then 1 else 0 end),
      sum(case when COALESCE(g.n,0)=0 then 1 else 0 end),
      sum(case when COALESCE(g.n,0)>0 and 1.0*COALESCE(g.a,0)/g.n>=? then g.n else 0 end)
      from resources r join _ag g on g.resource_id=r.id""", (th, th, th)).fetchone()
    print("门槛 %.0f%%: 达标卷 %d 题 %d | 不达标卷 %d | 空卷 %d" % (th*100, ok, qok, bad, empty))
