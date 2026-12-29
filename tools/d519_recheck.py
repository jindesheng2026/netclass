# -*- coding: utf-8 -*-
# D519 在池全库判据复扫 dry（只读，不写库）
import sqlite3, os, sys, collections
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("SELECT * FROM questions WHERE pickable=1").fetchall()
flag_cnt=collections.Counter(); sev1=collections.Counter(); total=0
sev1_examples={}
for r in rows:
    total+=1
    q={"id":r["id"],"rid":r["resource_id"],"seq":r["seq"],"qtype":r["qtype"],
       "stem":r["stem"] or "","options":r["options"] or "","answer":r["answer"] or "",
       "analysis":r["analysis"] or "","images":r["images"] or ""}
    for flag,sev,detail in qa.check_q(q):
        flag_cnt[flag]+=1
        if str(sev)=="1":
            sev1[flag]+=1
            sev1_examples.setdefault(flag,r["id"])
print("在池总数:",total)
print("\n== 各 flag 命中（全部 / sev1） ==")
for f,c in flag_cnt.most_common():
    print("  %-18s %6d  sev1=%5d  例#%s"%(f,c,sev1[f],sev1_examples.get(f,"")))
print("\nsev1 合计:",sum(sev1.values()))
con.close()
