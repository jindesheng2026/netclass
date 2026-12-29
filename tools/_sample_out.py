# -*- coding: utf-8 -*-
import sqlite3, csv, glob, os, random, collections
ROOT = r"E:\jin\netclass"; EXP = os.path.join(ROOT, "data", "export")
con = sqlite3.connect("file:%s/data/app.db?mode=ro" % ROOT, uri=True)
b = list(csv.DictReader(open(sorted(glob.glob(os.path.join(EXP, "outside_bucket_*.csv")))[-1], encoding="utf-8-sig")))

def show(qid, tag):
    d = con.execute("SELECT qtype,stem,options,answer,analysis,images,coalesce(has_answer,0) FROM questions WHERE id=?", (qid,)).fetchone()
    if not d: print(qid, "已删"); return
    qt, st, op, an, al, im, ha = d
    print("\n[%s] qid=%s qtype=%s ha=%s" % (tag, qid, qt, ha))
    print("  题干:", repr((st or "")[:100]))
    print("  选项:", repr((op or "")[:70]))
    print("  答案:", repr((an or "")[:50]))
    print("  解析:", repr((al or "")[:80]))
    print("  图:", repr((im or "")[:50]))

for flag, tag in [("img_head", "IMG_HEAD"), ("missing_script", "MISS_SCRIPT")]:
    g = [r["qid"] for r in b if r["flag"] == flag]
    print("\n===== %s 现存 %d 抽样5 =====" % (flag, len(g)))
    for q in random.sample(g, 5): show(q, tag)

am = [r["qid"] for r in b if r["flag"] == "analysis_mixed"]
print("\n===== analysis_mixed", len(am), "=====")
for q in am[:5]: show(q, "MIXED")

im = [r["qid"] for r in b if r["flag"] == "img_ref_absent"]
print("\n===== img_ref_absent", len(im), "抽样4 =====")
for q in random.sample(im, min(4, len(im))): show(q, "IMG_REF")
con.close()
