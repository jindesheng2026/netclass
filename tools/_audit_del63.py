# -*- coding: utf-8 -*-
import sqlite3, csv, glob, os, collections
ROOT = r"E:\jin\netclass"; EXP = os.path.join(ROOT, "data", "export")
con = sqlite3.connect("file:%s/data/app.db?mode=ro" % ROOT, uri=True)
cs = [x for x in glob.glob(os.path.join(EXP, "outside_del_20*.csv")) if not any(k in x for k in ("keep","final","bak"))]
rows = list(csv.DictReader(open(sorted(cs)[-1], encoding="utf-8-sig")))
gone, outside, inside, kinds = 0, 0, 0, collections.Counter()
for r in rows:
    x = con.execute("SELECT pickable,coalesce(has_answer,0) FROM questions WHERE id=?", (r["qid"],)).fetchone()
    if not x: gone += 1; continue
    kinds[r["kind"]] += 1
    if x[0] == 0: outside += 1
    else: inside += 1
print("清单", len(rows), "| 已不存在", gone, "| 池外", outside, "| 在池(异常)", inside)
print("分档", dict(kinds))
# 在池异常题列出
for r in rows:
    x = con.execute("SELECT pickable FROM questions WHERE id=?", (r["qid"],)).fetchone()
    if x and x[0] != 0: print("  在池异常", r["qid"], r["kind"])
con.close()
