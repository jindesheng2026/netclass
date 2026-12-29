# -*- coding: utf-8 -*-
import sqlite3, os, gzip, json, shutil, sys, time
sys.stdout.reconfigure(encoding="utf-8")
DB = r"E:\jin\netclass\data\app.db"
MEDIA = r"E:\jin\netclass\data\media"
rids = [730523, 737615, 35619, 35988]
con = sqlite3.connect(DB); con.row_factory = sqlite3.Row; cur = con.cursor()
ts = time.strftime("%Y%m%d_%H%M%S")
q = ",".join("?" * len(rids))
qs = cur.execute("select * from questions where resource_id in (%s)" % q, rids).fetchall()
bk = r"E:\jin\netclass\data\backup\_four4_del_%s.jsonl.gz" % ts
with gzip.open(bk, "wt", encoding="utf-8") as f:
    for r in qs: f.write(json.dumps(dict(r), ensure_ascii=False) + "\n")
bk2 = r"E:\jin\netclass\data\backup\_four4_res_%s.jsonl" % ts
rs = cur.execute("select * from resources where id in (%s)" % q, rids).fetchall()
with open(bk2, "w", encoding="utf-8") as f:
    for r in rs: f.write(json.dumps(dict(r), ensure_ascii=False) + "\n")
print("备份 题 %d 行 %.1f KB / 卷 %d 行" % (len(qs), os.path.getsize(bk)/1024, len(rs)))
cur.execute("create temp table _d(rid integer primary key)")
cur.executemany("insert into _d values(?)", [(r,) for r in rids])
cur.execute("create temp table _q(id integer primary key)")
cur.execute("insert into _q select id from questions where resource_id in (select rid from _d)")
nq = cur.execute("select count(*) from _q").fetchone()[0]
cur.execute("delete from manual_block where qid in (select id from _q)")
cur.execute("delete from question_fp where qid in (select id from _q)")
cur.execute("delete from questions where id in (select id from _q)")
cur.execute("delete from pool_block where rid in (select rid from _d)")
cur.execute("delete from resources where id in (select rid from _d)")
con.commit()
print("已删 题 %d 卷 %d" % (nq, len(rids)))
size = nf = nd = 0
for r in rids:
    p = os.path.join(MEDIA, str(r))
    if os.path.isdir(p):
        for root, _, fs in os.walk(p):
            for fn in fs:
                try: size += os.path.getsize(os.path.join(root, fn)); nf += 1
                except Exception: pass
        shutil.rmtree(p, ignore_errors=True); nd += 1
print("媒体目录 %d 个 / %d 文件 / %.1f MB" % (nd, nf, size/1048576))
print("库: 题 %d 卷 %d 可组卷 %d 空卷 %d 孤儿 %d" % (
    cur.execute("select count(*) from questions").fetchone()[0],
    cur.execute("select count(*) from resources").fetchone()[0],
    cur.execute("select count(*) from questions where pickable=1").fetchone()[0],
    cur.execute("select count(*) from resources where question_count=0").fetchone()[0],
    cur.execute("select count(*) from questions where resource_id not in (select id from resources)").fetchone()[0]))
print("媒体目录数", len(os.listdir(MEDIA)))
con.close()
