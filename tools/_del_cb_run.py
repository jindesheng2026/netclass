# -*- coding: utf-8 -*-
"""删除全部 cond_bad=1 题 + 收尾"""
import sqlite3, os, csv, shutil, time
DB = r"E:\jin\netclass\data\app.db"
t0 = time.time()
con = sqlite3.connect(DB, timeout=300); con.row_factory = sqlite3.Row
con.execute("PRAGMA temp_store=MEMORY")
rows = con.execute("""select q.id, q.resource_id, q.qtype, q.stem, q.answer, coalesce(q.cond_reason,'') cr,
  r.subject s, r.name nm from questions q join resources r on r.id=q.resource_id
  where coalesce(q.cond_bad,0)=1""").fetchall()
print("待删 %d 道，涉及卷 %d 个" % (len(rows), len(set(r['resource_id'] for r in rows))), flush=True)
p = r"E:\jin\netclass\data\export\删除_缺条件题_20261206.csv"
with open(p, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f); w.writerow(['题号','卷id','卷名','学科','题型','原因','题干前100','答案前40'])
    for r in rows:
        w.writerow([r['id'], r['resource_id'], r['nm'], r['s'], r['qtype'], r['cr'],
                    (r['stem'] or '').replace('\n',' ')[:100], (r['answer'] or '')[:40]])
print("清单 ->", p, os.path.getsize(p)//1024, "KB", flush=True)
with con:
    b = 0
    for i in range(0, len(rows), 5000):
        chunk = [(r['id'],) for r in rows[i:i+5000]]
        con.executemany("delete from questions where id=?", chunk); b += len(chunk)
    con.execute("delete from question_fp where qid not in (select id from questions)")
print("已删 %d，剩余题 %d，用时 %.0fs" % (b, con.execute("select count(*) from questions").fetchone()[0], time.time()-t0), flush=True)
con.execute("create temp table _agg as select resource_id rid, count(*) c, sum(case when has_answer=1 then 1 else 0 end) a from questions group by resource_id")
con.execute("create index x_agg on _agg(rid)")
con.execute("update resources set question_count=coalesce((select c from _agg where rid=resources.id),0), answer_count=coalesce((select a from _agg where rid=resources.id),0)")
con.commit()
print("计数重算完成，不一致 %d" % con.execute("select count(*) from resources r where question_count <> (select count(*) from questions q where q.resource_id=r.id)").fetchone()[0], flush=True)
empty = [r[0] for r in con.execute("select id from resources where question_count=0")]
sz = 0
for rid in empty:
    d = os.path.join(r"E:\jin\netclass\data\media", str(rid))
    if os.path.isdir(d): sz += sum(os.path.getsize(os.path.join(a,f)) for a,_,fs in os.walk(d) for f in fs)
print("空卷 %d 个，媒体 %.1f MB" % (len(empty), sz/1048576.0), flush=True)
if empty:
    con.executemany("delete from resources where id=?", [(i,) for i in empty]); con.commit()
    for rid in empty:
        d = os.path.join(r"E:\jin\netclass\data\media", str(rid))
        if os.path.isdir(d): shutil.rmtree(d, ignore_errors=True)
ids = set(r[0] for r in con.execute("select id from resources"))
md = r"E:\jin\netclass\data\media"
orph = [d for d in os.listdir(md) if os.path.isdir(os.path.join(md,d)) and d.isdigit() and int(d) not in ids]
print("收尾：resources %d ｜ 孤儿题 %d ｜ 孤儿媒体目录 %d ｜ 用时 %.0fs" % (
    con.execute("select count(*) from resources").fetchone()[0],
    con.execute("select count(*) from questions where resource_id not in (select id from resources)").fetchone()[0],
    len(orph), time.time()-t0), flush=True)
con.close()
