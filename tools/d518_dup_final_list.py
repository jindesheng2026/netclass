# -*- coding: utf-8 -*-
# 生成可安全去重清单 d518_dup_safe.csv 与留档清单 d518_dup_hold.csv
import sqlite3, os, sys, csv, re
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
def nz(s): return (s or "").strip()
def norm_ans(a): return re.sub(r'[\s（）()．.，,；;：:分]','',nz(a))
rows=list(csv.DictReader(open(os.path.join(ROOT,"data","export","d518_dup_r12.csv"),encoding="utf-8-sig")))
safe=[]; hold=[]
for r in rows:
    d=con.execute("SELECT answer,stem FROM questions WHERE id=?",(int(r["qid"]),)).fetchone()
    k=con.execute("SELECT answer,stem FROM questions WHERE id=?",(int(r["keep"]),)).fetchone()
    da,ka=nz(d["answer"]),nz(k["answer"])
    reason=""
    if r["op_same"]=="0": reason="选项不一致"
    elif da and ka and norm_ans(da)!=norm_ans(ka): reason="答案矛盾"
    if reason: hold.append([r["qid"],r["rid"],r["keep"],reason,da[:16],ka[:16],nz(d["stem"])[:40]])
    else: safe.append([r["qid"],r["rid"],r["keep"],r["score_d"],r["score_k"],nz(d["stem"])[:50]])
EXP=os.path.join(ROOT,"data","export")
with open(os.path.join(EXP,"d518_dup_safe.csv"),"w",newline="",encoding="utf-8-sig") as f:
    w=csv.writer(f); w.writerow(["qid","rid","keep","score_d","score_k","stem"]); w.writerows(safe)
with open(os.path.join(EXP,"d518_dup_hold.csv"),"w",newline="",encoding="utf-8-sig") as f:
    w=csv.writer(f); w.writerow(["qid","rid","keep","reason","ans_d","ans_k","stem"]); w.writerows(hold)
print("安全去重:",len(safe)," 留档:",len(hold))
con.close()
