# -*- coding: utf-8 -*-
import sqlite3, os, glob, re
DB=r"E:\jin\netclass\data\app.db"; OUT=r"E:\jin\netclass\data\export"
con=sqlite3.connect(DB); cur=con.cursor()
def q(sql): return cur.execute(sql).fetchone()[0]
print("=== 库内口径 ===")
print("total:", q("SELECT COUNT(*) FROM questions"))
print("opts_bad=1:", q("SELECT COUNT(*) FROM questions WHERE opts_bad=1"))
print("cond_bad=1:", q("SELECT COUNT(*) FROM questions WHERE cond_bad=1"))
print("txt_bad 非空:", q("SELECT COUNT(*) FROM questions WHERE txt_bad IS NOT NULL AND txt_bad!='' AND txt_bad!='0'"))
print("has_answer=0:", q("SELECT COUNT(*) FROM questions WHERE has_answer=0"))
print("在池(has_answer1+pickable1+is_final1+opts_bad0):",
      q("SELECT COUNT(*) FROM questions WHERE has_answer=1 AND pickable=1 AND is_final=1 AND COALESCE(opts_bad,0)=0"))
print("\n=== export 台账/候选 CSV ===")
for f in sorted(glob.glob(os.path.join(OUT,"*.csv"))):
    n=0
    try:
        import csv
        with open(f,encoding="utf-8-sig") as fh:
            n=sum(1 for _ in csv.DictReader(fh))
    except: pass
    print(f"{os.path.basename(f)}  行数≈{n}")
con.close()
