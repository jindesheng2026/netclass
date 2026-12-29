# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, random
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
def nz(s): return (s or "").strip()
NUM=re.compile(r'[（(]\s*[1-9]\s*[)）]')
rows=[]
for r in con.execute("SELECT id,resource_id,analysis,stem FROM questions WHERE pickable=1"):
    an=nz(r["analysis"])
    if len(an)<40: continue
    n1=an.count("（1）")+an.count("(1)"); jie=an.count("解：")+an.count("解:")
    if n1>=2 and jie>=1: rows.append(r)
random.seed(23)
for r in random.sample(rows,20):
    print("\n===== #%d rid=%s ====="%(r["id"],r["resource_id"]))
    print("干:",nz(r["stem"])[:50])
    print(nz(r["analysis"])[:360])
con.close()
