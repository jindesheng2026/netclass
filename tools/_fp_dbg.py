# -*- coding: utf-8 -*-
import sqlite3, sys
sys.path.insert(0, r"E:\jin\netclass")
import dedupe, importlib
importlib.reload(dedupe)
print("MIN_LEN =", dedupe.MIN_LEN)
con = sqlite3.connect(r"E:\jin\netclass\data\app.db")
print("--- 该组的题：题号/题型/归一化长度/是否有fp")
rows = con.execute("""select q.id, q.qtype, q.stem, q.options,
   (select count(*) from question_fp f where f.qid=q.id) hasfp
 from questions q where q.stem like '下列运算正确的是%' limit 6""").fetchall()
for r in rows:
    s = dedupe.norm(r[2])
    print("   #%s %-6s len=%d hasfp=%s  fp=%s" % (r[0], r[1], len(s), r[4], dedupe.fp_of(r[2], r[3], r[1])))
    print("      ", repr(r[2][:40]))
# 组大小
print("\n--- 该 fp 组大小")
fps = con.execute("select distinct f.fp from question_fp f join questions q on q.id=f.qid where q.stem like '下列运算正确的是%'").fetchall()
for fp, in fps[:5]:
    n = con.execute("select count(*) from question_fp where fp=?", (fp,)).fetchone()[0]
    q = con.execute("""select q.id,q.qtype,substr(q.stem,1,30) s,substr(coalesce(q.options,''),1,50) o from question_fp f join questions q on q.id=f.qid where f.fp=? limit 3""", (fp,)).fetchall()
    print("   fp=%s n=%d" % (fp, n))
    for x in q: print("      #%s %s | %s | %s" % (x[0], x[1], x[2], x[3]))
con.close()
