# -*- coding: utf-8 -*-
import sqlite3, os, time
DB = r"E:\jin\netclass\data\app.db"
con = sqlite3.connect(DB)
con.isolation_level = None

print("--- 清理前")
for t in ("_del_nonstem", "_lag_bak"):
    try:
        n = con.execute("select count(*) from %s" % t).fetchone()[0]
        print("   %-14s %d 行" % (t, n))
    except Exception as e:
        print("   %-14s 不存在" % t)

t = time.time()
for tb in ("_del_nonstem", "_lag_bak"):
    con.execute("DROP TABLE IF EXISTS %s" % tb)
print("DROP 完成 %.1fs" % (time.time()-t))

t = time.time(); con.execute("VACUUM"); print("VACUUM %.0fs" % (time.time()-t))

print("\n--- 清理后")
print("   questions %d" % con.execute("select count(*) from questions").fetchone()[0])
print("   resources %d" % con.execute("select count(*) from resources").fetchone()[0])
for r in con.execute("select name from sqlite_master where type='table' and name like '\\_%' escape '\\'"):
    print("   残留临时表:", r[0])
con.close()
print("   DB %.1f MB" % (os.path.getsize(DB)/1048576.0))

print("\n--- 删除本次备份")
for p in (r"E:\jin\netclass\data\backup\_del_nonstem_20261206.jsonl.gz",
          r"E:\jin\netclass\data\backup\_empty_res_20261206.jsonl.gz",
          r"E:\jin\netclass\data\export\_media_orphan_20261206.csv"):
    if os.path.exists(p):
        print("   %s  %.1f MB  删除" % (os.path.basename(p), os.path.getsize(p)/1048576.0))
        os.remove(p)
    else:
        print("   %s  不存在" % os.path.basename(p))
print("完成")
