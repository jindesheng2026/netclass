import sys, os, sqlite3, time
sys.path.insert(0, r'E:\jin\netclass'); os.chdir(r'E:\jin\netclass')
c=sqlite3.connect(r'E:\jin\netclass\data\app.db', timeout=60); c.text_factory=str; cur=c.cursor()
t=time.time()
cur.execute("drop table if exists _ac_tmp")
cur.execute("create temp table _ac_tmp as select resource_id, count(*) c from questions where has_answer=1 group by resource_id")
print('聚合', cur.execute("select count(*) from _ac_tmp").fetchone()[0], '%.0fs'%(time.time()-t))
cur.execute("""update resources set answer_count=coalesce((select c from _ac_tmp t where t.resource_id=resources.id),0)
 where answer_count <> coalesce((select c from _ac_tmp t where t.resource_id=resources.id),0)""")
c.commit(); print('修正资源', cur.rowcount, '%.0fs'%(time.time()-t))
print('资源合计', cur.execute("select sum(answer_count) from resources").fetchone()[0],
      '题目合计', cur.execute("select count(*) from questions where has_answer=1").fetchone()[0])
