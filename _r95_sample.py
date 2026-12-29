# -*- coding: utf-8 -*-
import csv, sqlite3, os, random
OUT=r"E:\jin\netclass\data\export"; DB=r"E:\jin\netclass\data\app.db"
rows=list(csv.DictReader(open(os.path.join(OUT,"_p07_回源台账_20261216.csv"),encoding="utf-8-sig")))
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row; cur=con.cursor()
from collections import defaultdict
by=defaultdict(list)
for r in rows: by[r["档位"]].append(r)
random.seed(7)
for tier in ["A_优先核对","B_补答案解析","C_回源重建"]:
    print("#"*100); print(tier)
    for r in random.sample(by[tier],5):
        q=cur.execute("SELECT id,seq,stem,options,answer FROM questions WHERE id=?",(r["id"],)).fetchone()
        print("-"*80)
        print(f"#{q['id']} seq={q['seq']} 标签={r['问题标签']}")
        print(" 题干:",(q["stem"] or "")[:120].replace("\n"," "))
        print(" 选项:",(q["options"] or "")[:100].replace("\n"," "))
        print(" 答案:",(q["answer"] or "")[:60].replace("\n"," "))
con.close()
