# -*- coding: utf-8 -*-
import sqlite3, os, sys, csv, random, json
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
def nz(s): return (s or "").strip()
rows=list(csv.DictReader(open(os.path.join(ROOT,"data","export","d518_dup_r12.csv"),encoding="utf-8-sig")))
same=[r for r in rows if r["op_same"]=="1"]; mm=[r for r in rows if r["op_same"]=="0"]
def show(qid,keep):
    for q in (qid,keep):
        r=con.execute("SELECT id,stem,options,answer FROM questions WHERE id=?",(int(q),)).fetchone()
        if r: print("   #%d 答:%s 干:%s"%(r["id"],nz(r["answer"])[:12],nz(r["stem"])[:36]))
        if r: print("      选:",nz(r["options"])[:70])
print("=== 选项不一致 3 条 ===")
for r in mm: show(r["qid"],r["keep"])
random.seed(11)
print("\n=== 一致副本随机 20 条 ===")
for r in random.sample(same,20): show(r["qid"],r["keep"])
con.close()
