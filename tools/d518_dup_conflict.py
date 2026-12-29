# -*- coding: utf-8 -*-
import sqlite3, os, sys, csv, re
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
def nz(s): return (s or "").strip()
def norm_ans(a):
    a=nz(a)
    a=re.sub(r'[\s（）()．.，,；;：:分]','',a)
    return a
rows=list(csv.DictReader(open(os.path.join(ROOT,"data","export","d518_dup_r12.csv"),encoding="utf-8-sig")))
conflict=[]; safe=[]; mm=[]
for r in rows:
    if r["op_same"]=="0":
        mm.append(r); continue
    d=con.execute("SELECT answer FROM questions WHERE id=?",(int(r["qid"]),)).fetchone()
    k=con.execute("SELECT answer FROM questions WHERE id=?",(int(r["keep"]),)).fetchone()
    da,ka=nz(d["answer"]),nz(k["answer"])
    if da and ka and norm_ans(da)!=norm_ans(ka):
        conflict.append((r["qid"],r["keep"],da[:12],ka[:12]))
    else:
        safe.append(r["qid"])
print("总副本:",len(rows)," 选项不一致留档:",len(mm)," 答案矛盾留档:",len(conflict)," 可安全去重:",len(safe))
print("\n--- 答案矛盾对 ---")
for c in conflict: print("  #%s 保#%s 副本答:%s 主条答:%s"%c)
con.close()
