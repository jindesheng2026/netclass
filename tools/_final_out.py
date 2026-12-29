# -*- coding: utf-8 -*-
import sqlite3, csv, glob, os, collections
ROOT = r"E:\jin\netclass"; EXP = os.path.join(ROOT, "data", "export")
con = sqlite3.connect("file:%s/data/app.db?mode=ro" % ROOT, uri=True)
d = list(csv.DictReader(open(sorted(glob.glob(os.path.join(EXP, "outside_del_final_*.csv")))[-1], encoding="utf-8-sig")))
k = list(csv.DictReader(open(sorted(glob.glob(os.path.join(EXP, "outside_del_keep_*.csv")))[-1], encoding="utf-8-sig")))

ids = [r["qid"] for r in d]
ph = ",".join("?" * len(ids))
alive = con.execute(f"SELECT count(*) FROM questions WHERE id IN ({ph})", ids).fetchone()[0]
pool = con.execute(f"SELECT count(*) FROM questions WHERE id IN ({ph}) AND pickable=0", ids).fetchone()[0]
print("删除候选", len(ids), "现存", alive, "池外", pool)
print("分组", dict(collections.Counter(r["bucket"] for r in d)))
print("has_answer 分布", dict(collections.Counter(r["has_answer"] for r in d)))

print("\n剔除 4 条:")
for r in k:
    if r["keep_reason"].startswith(("有选项", "RELIC")):
        print("  ", r["qid"], r["keep_reason"], r["flag"], repr(r["stem"][:50]))

# 留档大档（unsalvage 清单）
u = list(csv.DictReader(open(sorted(glob.glob(os.path.join(EXP, "outside_unsalvage_*.csv")))[-1], encoding="utf-8-sig")))
print("\n留档/可修/挂标分布:", dict(collections.Counter(r["bucket"] for r in u if not r["bucket"].startswith("D_"))))

q1 = lambda s: con.execute(s).fetchone()[0]
print("\n总题", q1("SELECT count(*) FROM questions"),
      "| 在池", q1("SELECT count(*) FROM questions WHERE pickable=1"),
      "| 池外", q1("SELECT count(*) FROM questions WHERE pickable=0"))
con.close()
