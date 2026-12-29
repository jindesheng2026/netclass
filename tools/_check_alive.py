# -*- coding: utf-8 -*-
"""复核 bucket/keep 清单现存性，并对删除候选逐条读字段终核。"""
import sqlite3, csv, os, glob, collections, sys
ROOT = r"E:\jin\netclass"; EXP = os.path.join(ROOT, "data", "export")
con = sqlite3.connect("file:%s/data/app.db?mode=ro" % ROOT, uri=True)

print("当前库: 总", con.execute("select count(*) from questions").fetchone()[0],
      "在池", con.execute("select count(*) from questions where pickable=1").fetchone()[0],
      "池外", con.execute("select count(*) from questions where pickable<>1").fetchone()[0],
      "active flag", con.execute("select count(*) from quality_flags where active=1").fetchone()[0])

b = list(csv.DictReader(open(sorted(glob.glob(os.path.join(EXP, "pool_bucket_*.csv")))[-1], encoding="utf-8-sig")))
k = list(csv.DictReader(open(sorted(glob.glob(os.path.join(EXP, "pool_tightkeep_*.csv")))[-1], encoding="utf-8-sig")))

def alive(qid):
    return con.execute("SELECT id FROM questions WHERE id=?", (qid,)).fetchone() is not None

for name, rows in (("bucket", b), ("keep", k)):
    dead = [r for r in rows if not alive(r["qid"])]
    print(name, "总数", len(rows), "已删", len(dead), "现存", len(rows) - len(dead))

# 删除候选逐条终核
delq = [r for r in b if r["bucket"] in ("DEL_SAFE", "DEL_TIGHT")]
print("\n=== 删除候选", len(delq), "===")
for r in delq:
    d = con.execute("""SELECT qtype,stem,options,answer,analysis,images,coalesce(has_answer,0)
        FROM questions WHERE id=?""", (r["qid"],)).fetchone()
    if not d:
        print(r["qid"], "已删"); continue
    qt, st, op, an, al, im, ha = d
    print("\n[%s/%s] qid=%s qtype=%s ha=%s" % (r["bucket"], r["flag"], r["qid"], qt, ha))
    print("  题干:", repr((st or "")[:120]))
    print("  选项:", repr((op or "")[:100]))
    print("  答案:", repr((an or "")[:60]))
    print("  解析:", repr((al or "")[:80]))
    print("  图:", repr((im or "")[:40]))
con.close()
