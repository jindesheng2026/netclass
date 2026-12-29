# -*- coding: utf-8 -*-
"""清掉 D173 判定的 36,202 道数学坏文本题：先备份，再删题/空卷/媒体"""
import sqlite3, json, gzip, time, os, sys
sys.stdout.reconfigure(encoding="utf-8")
DB=r"E:\jin\netclass\data\app.db"
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row
t0=time.time()

ids=[r[0] for r in con.execute("select id from questions where txt_bad=1")]
print("待清:", len(ids))
stamp=time.strftime("%Y%m%d_%H%M%S")
bak=r"E:\jin\netclass\data\backup\_txtbad_del_%s.jsonl.gz" % stamp
with gzip.open(bak,"wt",encoding="utf-8") as f:
    for i in range(0,len(ids),2000):
        chunk=ids[i:i+2000]
        q="select * from questions where id in (%s)" % ",".join("?"*len(chunk))
        for r in con.execute(q, chunk):
            f.write(json.dumps(dict(r), ensure_ascii=False)+"\n")
print("备份:", bak, "%.1f MB" % (os.path.getsize(bak)/1048576))

# 受影响卷
con.execute("drop table if exists _del_rids")
con.execute("create temp table _del_rids as select distinct resource_id rid from questions where txt_bad=1")
print("涉及卷:", con.execute("select count(*) from _del_rids").fetchone()[0])

con.execute("delete from questions where txt_bad=1")
con.commit()
print("删题完成", con.execute("select count(*) from questions").fetchone()[0], "%.0fs"%(time.time()-t0))

# 重算受影响卷题数
con.execute("drop table if exists _agg")
con.execute("""create temp table _agg as
  select q.resource_id rid, count(*) cnt, sum(case when q.has_answer=1 then 1 else 0 end) ac
  from questions q where q.resource_id in (select rid from _del_rids) group by q.resource_id""")
con.execute("create index if not exists temp.idx_agg on _agg(rid)")
con.execute("""update resources set question_count=(select cnt from _agg where rid=resources.id),
                 answer_count=(select ac from _agg where rid=resources.id)
               where id in (select rid from _agg)""")
con.execute("update resources set question_count=0, answer_count=0 where id in (select rid from _del_rids) and id not in (select rid from _agg)")
con.commit()

empt=[r["id"] for r in con.execute("select id from resources where question_count=0 and id in (select rid from _del_rids)")]
print("变空卷:", len(empt))
freed=0
for rid in empt:
    d=os.path.join(r"E:\jin\netclass\data\media", str(rid))
    if os.path.isdir(d):
        for root,_,fs in os.walk(d):
            for x in fs:
                try: freed+=os.path.getsize(os.path.join(root,x))
                except OSError: pass
        import shutil; shutil.rmtree(d, ignore_errors=True)
if empt:
    con.execute("delete from resources where id in (%s)" % ",".join(str(x) for x in empt))
con.commit()
print("释放媒体 %.1f MB" % (freed/1048576))

# 指纹孤儿
con.execute("delete from question_fp where qid not in (select id from questions)")
con.commit()
print("指纹行:", con.execute("select count(*) from question_fp").fetchone()[0])
print("题:", con.execute("select count(*) from questions").fetchone()[0])
print("卷:", con.execute("select count(*) from resources").fetchone()[0])
print("可组卷:", con.execute("select count(*) from questions where pickable=1").fetchone()[0])
print("数学:", con.execute("""select count(*) from questions q join resources r on q.resource_id=r.id where r.subject='数学'""").fetchone()[0])
print("数学可组卷:", con.execute("""select count(*) from questions q join resources r on q.resource_id=r.id
   where r.subject='数学' and q.pickable=1""").fetchone()[0])
print("空卷残留:", con.execute("select count(*) from resources where question_count=0").fetchone()[0])
print("%.0fs"%(time.time()-t0))
