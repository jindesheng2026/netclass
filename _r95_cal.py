# -*- coding: utf-8 -*-
import csv, sqlite3, os, json, re
OUT=r"E:\jin\netclass\data\export"; DB=r"E:\jin\netclass\data\app.db"
rows=list(csv.DictReader(open(os.path.join(OUT,"_r95_A档预检分类_20261216.csv"),encoding="utf-8-sig")))
ok=[r for r in rows if r["tag"]=="选项健全-可核回池"]
bad=[r for r in rows if r["tag"]!="选项健全-可核回池"]
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row; cur=con.cursor()
def show(r):
    q=cur.execute("SELECT stem,options,answer FROM questions WHERE id=?",(r["id"],)).fetchone()
    print("-"*80)
    print(f"#{r['id']} answer={q['answer']}")
    print(" 题干:",(q["stem"] or "")[:90])
    print(" 选项:",q["options"])
print("===== 健全 =====")
for r in ok: show(r)
print("\n===== 散落抽样 12 =====")
import random; random.seed(3)
for r in random.sample(bad,12): show(r)
con.close()
