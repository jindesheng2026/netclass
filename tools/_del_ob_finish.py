import sqlite3, os, shutil
con = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=300)
con.execute("PRAGMA temp_store=MEMORY")
con.execute("create temp table _agg as select resource_id rid, count(*) c, sum(case when has_answer=1 then 1 else 0 end) a from questions group by resource_id")
con.execute("create index x_agg on _agg(rid)")
print("聚合完成", con.execute("select count(*) from _agg").fetchone()[0], flush=True)
con.execute("update resources set question_count=coalesce((select c from _agg where rid=resources.id),0), answer_count=coalesce((select a from _agg where rid=resources.id),0)")
con.commit()
bad = con.execute("select count(*) from resources r where question_count <> (select count(*) from questions q where q.resource_id=r.id)").fetchone()[0]
print("重算完成，仍不一致:", bad, flush=True)
empty = [r[0] for r in con.execute("select id from resources where question_count=0")]
print("空卷:", len(empty), empty[:15], flush=True)
size = 0
for rid in empty:
    d = os.path.join(r"E:\jin\netclass\data\media", str(rid))
    if os.path.isdir(d):
        size += sum(os.path.getsize(os.path.join(a,f)) for a,_,fs in os.walk(d) for f in fs)
print("空卷媒体 %.1f MB" % (size/1048576.0), flush=True)
if empty:
    con.executemany("delete from resources where id=?", [(i,) for i in empty]); con.commit()
    for rid in empty:
        d = os.path.join(r"E:\jin\netclass\data\media", str(rid))
        if os.path.isdir(d): shutil.rmtree(d, ignore_errors=True)
print("resources:", con.execute("select count(*) from resources").fetchone()[0])
print("孤儿题:", con.execute("select count(*) from questions where resource_id not in (select id from resources)").fetchone()[0])
ids = set(r[0] for r in con.execute("select id from resources"))
md = r"E:\jin\netclass\data\media"
orph = [d for d in os.listdir(md) if os.path.isdir(os.path.join(md,d)) and d.isdigit() and int(d) not in ids]
print("孤儿媒体目录:", len(orph))
con.close()
