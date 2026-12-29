# -*- coding: utf-8 -*-
import sqlite3, os
os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data\app.db", timeout=900)
c.execute("PRAGMA busy_timeout=900000")

print("=== 按格式统计卷数 / 解析状态 ===")
rows = c.execute("""SELECT ext, parse_status, COUNT(*) n
  FROM resources GROUP BY ext, parse_status ORDER BY ext, n DESC""").fetchall()
from collections import defaultdict
agg = defaultdict(lambda: defaultdict(int))
for ext, st, n in rows:
    agg[ext][st] += n
    agg[ext]["__total__"] += n
for ext in sorted(agg):
    d = agg[ext]
    print(f"\n{ext}  总卷 {d['__total__']}")
    for st in sorted(d):
        if st != "__total__":
            print(f"   {st}: {d[st]}")

print("\n=== 按格式统计题量 / pickable ===")
for r in c.execute("""SELECT r.ext, COUNT(q.id), SUM(q.pickable=1),
   SUM(COALESCE(q.opts_bad,0)=1)
   FROM questions q JOIN resources r ON r.id=q.resource_id
   GROUP BY r.ext ORDER BY r.ext""").fetchall():
    print(f"  {r[0]}: 题 {r[1]}  在池 {r[2]}  opts_bad {r[3]}")

# .doc 失败卷清单量级
print("\n=== .doc 各状态明细 ===")
for r in c.execute("""SELECT parse_status, COUNT(*) FROM resources
  WHERE ext='.doc' GROUP BY parse_status""").fetchall():
    print("  ", r)
c.close()
