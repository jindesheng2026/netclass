# -*- coding: utf-8 -*-
"""回填题干指纹表 question_fp（入库查重的地基）"""
import sqlite3, sys, time
sys.path.insert(0, r"E:\jin\netclass")
import dedupe

DB = r"E:\jin\netclass\data\app.db"
con = sqlite3.connect(DB)
con.execute("PRAGMA journal_mode=WAL")
con.execute("PRAGMA synchronous=NORMAL")

t0 = time.time()
con.execute("DELETE FROM question_fp")
n = reg = 0
buf = []
for qid, stem, options, qtype in con.execute("SELECT id, stem, options, qtype FROM questions"):
    n += 1
    fp = dedupe.fp_of(stem, options, qtype)
    if fp:
        buf.append((fp, qid))
    if len(buf) >= 20000:
        con.executemany("INSERT OR IGNORE INTO question_fp(fp,qid) VALUES(?,?)", buf)
        reg += len(buf); buf = []
        print("  %d 题 / %d 指纹  %.0fs" % (n, reg, time.time() - t0), flush=True)
if buf:
    con.executemany("INSERT OR IGNORE INTO question_fp(fp,qid) VALUES(?,?)", buf)
    reg += len(buf)
con.commit()
print("完成：扫 %d 题，登记 %d 指纹（%.1f%%），%.0fs" % (n, reg, 100.0*reg/max(n,1), time.time()-t0))

print("\n--- 指纹重复分布")
for r in con.execute("""select cnt, count(*) f from (
   select fp, count(*) cnt from question_fp group by fp) group by cnt order by cnt limit 8"""):
    print("   同题 %2d 道：%6d 组" % (r[0], r[1]))
tot_grp, dup_grp, dup_q = con.execute("""select count(*),
   sum(case when c>1 then 1 else 0 end), sum(case when c>1 then c-1 else 0 end)
   from (select fp, count(*) c from question_fp group by fp)""").fetchone()
print("   指纹组 %d，重复组 %d，冗余题 %d" % (tot_grp, dup_grp, dup_q or 0))
print("\n--- 单指纹最多命中 Top8")
con.row_factory = sqlite3.Row
for r in con.execute("""select count(*) c, min(q.stem) s from question_fp f join questions q on q.id=f.qid
 group by f.fp order by c desc limit 8"""):
    print("   %4d 题  %s" % (r['c'], (r['s'] or '').replace(chr(10),' ')[:64]))
con.close()
