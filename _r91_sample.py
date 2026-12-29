# -*- coding: utf-8 -*-
import sqlite3, os, csv, random
os.chdir(r"E:\jin\netclass")
c=sqlite3.connect(r"data/app.db",timeout=900000); c.row_factory=sqlite3.Row
for fn in ("根式题干被求数丢失候选_20261216.csv","根式答案分式散落候选_20261216.csv"):
    rows=list(csv.DictReader(open(os.path.join("data/export",fn),encoding="utf-8-sig")))
    print("\n=====",fn,len(rows))
    random.seed(3)
    for x in random.sample(rows,min(8,len(rows))):
        r=c.execute("SELECT stem,answer,analysis FROM questions WHERE id=?",(x["id"],)).fetchone()
        print(f"\n#{x['id']} ans={r['answer']!r}")
        print(" stem:",(r['stem'] or "")[:70])
        print(" ana:",(r['analysis'] or "")[:90].replace("\n"," | "))
c.close()
