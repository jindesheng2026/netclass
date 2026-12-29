# -*- coding: utf-8 -*-
import sqlite3, csv, os, glob, random
ROOT = r"E:\jin\netclass"; EXP = os.path.join(ROOT, "data", "export")
con = sqlite3.connect("file:%s/data/app.db?mode=ro" % ROOT, uri=True)
b = list(csv.DictReader(open(sorted(glob.glob(os.path.join(EXP, "pool_bucket_*.csv")))[-1], encoding="utf-8-sig")))
k = list(csv.DictReader(open(sorted(glob.glob(os.path.join(EXP, "pool_tightkeep_*.csv")))[-1], encoding="utf-8-sig")))

def show(qid, tag):
    d = con.execute("SELECT stem,options,answer,analysis,images FROM questions WHERE id=?", (qid,)).fetchone()
    if not d: print(qid, "已删"); return
    st, op, an, al, im = d
    print("\n[%s] qid=%s" % (tag, qid))
    print("  题干:", repr((st or "")[:90]))
    print("  答案:", repr((an or "")[:50]))
    print("  解析:", repr((al or "")[:160]))

am = [r for r in b if r["bucket"] == "FIX"]
print("=== analysis_mixed 现存", len(am), "抽样5 ===")
for r in random.sample(am, 5): show(r["qid"], "FIX")

em = [r for r in k if r["tight"].startswith("has_ans嵌答案")]
print("\n=== 嵌答案 现存", len(em), "抽样4 ===")
for r in random.sample(em, 4): show(r["qid"], "EMBED")
con.close()
