# -*- coding: utf-8 -*-
"""清理 question_count=0 的空卷：备份 -> 删除 -> 联动清 copyright_tier / pool_block"""
import sqlite3, json, gzip, os, time

DB = r"E:\jin\netclass\data\app.db"
BAK = r"E:\jin\netclass\data\backup\_empty_res_20261206.jsonl.gz"
E = "coalesce(question_count,0)=0"

con = sqlite3.connect(DB)
con.row_factory = sqlite3.Row
cols = [r[1] for r in con.execute("PRAGMA table_info(resources)")]

# 1. 备份
t0 = time.time(); n = 0
with gzip.open(BAK, 'wt', encoding='utf-8', compresslevel=6) as f:
    for row in con.execute("SELECT %s FROM resources WHERE %s ORDER BY id" % (','.join(cols), E)):
        f.write(json.dumps(dict(row), ensure_ascii=False) + '\n'); n += 1
print("备份 %d 卷 -> %s (%.1f MB) %.0fs" % (n, BAK, os.path.getsize(BAK)/1048576.0, time.time()-t0))

ids = [r[0] for r in con.execute("SELECT id FROM resources WHERE %s" % E)]
print("待删卷 %d" % len(ids))

# 2. 删除
con.isolation_level = None
t = time.time()
con.execute("BEGIN IMMEDIATE")
con.execute("CREATE TEMP TABLE _e(id INTEGER PRIMARY KEY)")
con.executemany("INSERT INTO _e VALUES(?)", [(i,) for i in ids])
a = con.execute("DELETE FROM copyright_tier WHERE resource_id IN (SELECT id FROM _e)").rowcount
b = con.execute("DELETE FROM pool_block WHERE rid IN (SELECT id FROM _e)").rowcount
c = con.execute("DELETE FROM resources WHERE id IN (SELECT id FROM _e)").rowcount
con.execute("COMMIT")
print("删除 copyright_tier %d / pool_block %d / resources %d  用时 %.1fs" % (a, b, c, time.time()-t))

print("\n剩余 resources: %d（原 71775）" % con.execute("select count(*) from resources").fetchone()[0])
print("剩余 questions: %d" % con.execute("select count(*) from questions").fetchone()[0])
print("仍为 0 题的卷: %d" % con.execute("select count(*) from resources where coalesce(question_count,0)=0").fetchone()[0])
print("孤儿题（resource 已不存在）: %d" % con.execute("select count(*) from questions q where not exists(select 1 from resources r where r.id=q.resource_id)").fetchone()[0])
con.close()
