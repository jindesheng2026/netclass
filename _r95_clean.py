# -*- coding: utf-8 -*-
import csv, sqlite3, os, random
OUT=r"E:\jin\netclass\data\export"; DB=r"E:\jin\netclass\data\app.db"
rows=[r for r in csv.DictReader(open(os.path.join(OUT,"_r95_A档残缺分级_20261216.csv"),encoding="utf-8-sig"))]
clean=[r for r in rows if r["grade"]=="0残缺-候选回池"]
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row; cur=con.cursor()
random.seed(11)
for r in random.sample(clean,15):
    q=cur.execute("SELECT stem,options,answer FROM questions WHERE id=?",(r["id"],)).fetchone()
    print("-"*80)
    print(f"#{r['id']} ans={q['answer']}")
    print(" 题干:",(q["stem"] or "")[:75])
    print(" 选项:",q["options"])
con.close()
