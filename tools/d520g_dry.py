# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, collections
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa, img_guard
MED=os.path.join(ROOT,"data","media")
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("SELECT id,resource_id,seq,qtype,stem,options,answer,analysis FROM questions WHERE pickable=1").fetchall()
IMG_OK=re.compile(r'【IMG:([^】\n]{1,160})】')
HEAD=re.compile(r'【IMG:([^】\n]{0,160})')
can=0; cannot=0; still=0
fix_rows=[]
for r in rows:
    an=r["analysis"] or ""
    if "【IMG:" not in an: continue
    ok=len(IMG_OK.findall(an)); allh=len(HEAD.findall(an))
    if allh<=ok: continue
    d=os.path.join(MED,str(r["resource_id"]))
    nv,k=img_guard.close_heads(an,d)
    remain=len(HEAD.findall(nv))-len(IMG_OK.findall(nv))
    if k>0 and remain==0:
        can+=1; fix_rows.append((r["id"],r["resource_id"],k,nv))
    else:
        cannot+=1
        if remain>0: still+=1
print("可完全闭合:",can," 不可闭合:",cannot,"(其中仍残留断头:",still,")")
for rid_,r,k,nv in fix_rows[:10]:
    print("\n#%d rid=%s 补%d"%(rid_,r,k))
    print("  ",nv[:120].replace("\n"," "))
con.close()
