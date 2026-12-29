# -*- coding: utf-8 -*-
import sqlite3, csv, glob, os
ROOT = r"E:\jin\netclass"; EXP = os.path.join(ROOT, "data", "export")
con = sqlite3.connect("file:%s/data/app.db?mode=ro" % ROOT, uri=True)
src = sorted(glob.glob(os.path.join(EXP, "outside_unsalvage_*.csv")))[-1]
rows = [r for r in csv.DictReader(open(src, encoding="utf-8-sig")) if r["bucket"].startswith("D_")]
print("D 档", len(rows))
by = {}
for r in rows: by.setdefault(r["bucket"], []).append(r)
for b, rs in by.items():
    print("\n########", b, len(rs))
    for r in rs:
        d = con.execute("SELECT qtype,stem,options,answer,analysis,images,coalesce(has_answer,0) FROM questions WHERE id=?", (r["qid"],)).fetchone()
        if not d: print(r["qid"], "已删"); continue
        qt, st, op, an, al, im, ha = d
        print("\n[%s] qid=%s %s ha=%s flag=%s" % (b, r["qid"], qt, ha, r["flag"]))
        print("  题干:", repr((st or "")[:110]))
        print("  选项:", repr((op or "")[:60]))
        print("  答案:", repr((an or "")[:45]))
        print("  解析:", repr((al or "")[:70]))
        print("  图:", repr((im or "")[:40]))
con.close()
