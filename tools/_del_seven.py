# -*- coding: utf-8 -*-
"""七科体检命中题删除（全字段备份 -> 删 -> 重算卷 -> 删空卷+媒体）"""
import sqlite3, csv, os, gzip, json, shutil, sys, time
sys.stdout.reconfigure(encoding="utf-8")
DB = r"E:\jin\netclass\data\app.db"
SRC = r"E:\jin\netclass\data\backup\_seven_hits_final_20261206.csv"
ids = sorted({int(r["qid"]) for r in csv.DictReader(open(SRC, encoding="utf-8-sig"))})
print("待删:", len(ids))
con = sqlite3.connect(DB); con.row_factory = sqlite3.Row; cur = con.cursor()
ts = time.strftime("%Y%m%d_%H%M%S")
bk = r"E:\jin\netclass\data\backup\_seven_del_%s.jsonl.gz" % ts
q = ",".join("?" * len(ids))
rows = cur.execute("select * from questions where id in (%s)" % q, ids).fetchall()
cols = [d[0] for d in cur.description]
with gzip.open(bk, "wt", encoding="utf-8") as f:
    for r in rows: f.write(json.dumps(dict(r), ensure_ascii=False) + "\n")
print("备份 %d 行 -> %s (%.0f KB)" % (len(rows), bk, os.path.getsize(bk) / 1024))
rids = [r[0] for r in cur.execute("select distinct resource_id from questions where id in (%s)" % q, ids)]
print("涉及卷:", len(rids))
cur.execute("create temp table _del(id integer primary key)")
cur.executemany("insert into _del values(?)", [(i,) for i in ids])
cur.execute("delete from manual_block where qid in (select id from _del)")
cur.execute("delete from question_fp where qid in (select id from _del)")
cur.execute("delete from questions where id in (select id from _del)")
n_del = cur.rowcount; con.commit()
print("已删题:", n_del)
cur.execute("create temp table _agg as select resource_id, count(*) n from questions where resource_id in (%s) group by resource_id" % ",".join("?" * len(rids)), rids)
cur.execute("update resources set question_count = coalesce((select n from _agg a where a.resource_id=resources.id),0) where id in (%s)" % ",".join("?" * len(rids)), rids)
con.commit()
empty = [e[0] for e in cur.execute("select id from resources where question_count=0 and id in (%s)" % ",".join("?" * len(rids)), rids)]
size = nfile = 0
med = r"E:\jin\netclass\data\media"
for e in empty:
    p = os.path.join(med, str(e))
    if os.path.isdir(p):
        for root, _, fs in os.walk(p):
            for fn in fs:
                try: size += os.path.getsize(os.path.join(root, fn)); nfile += 1
                except Exception: pass
        shutil.rmtree(p, ignore_errors=True)
if empty:
    cur.executemany("delete from resources where id=?", [(e,) for e in empty]); con.commit()
print("变空并删除的卷:", len(empty), " 媒体 %d 文件 %.1f MB" % (nfile, size / 1048576))
cur.execute("delete from question_fp where qid not in (select id from questions)"); con.commit()
print("库现状: 题 %d 卷 %d 可组卷 %d" % (
    cur.execute("select count(*) from questions").fetchone()[0],
    cur.execute("select count(*) from resources").fetchone()[0],
    cur.execute("select count(*) from questions where pickable=1").fetchone()[0]))
print("残留:", cur.execute("select count(*) from questions where id in (select id from _del)").fetchone()[0])
con.close()
