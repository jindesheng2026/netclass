# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, collections
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa, img_guard
MED=os.path.join(ROOT,"data","media")
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("SELECT id,resource_id,stem,options,answer,analysis FROM questions WHERE pickable=1").fetchall()
IMG_OK=re.compile(r'【IMG:([^】\n]{1,160})】'); HEAD=re.compile(r'【IMG:([^】\n]{0,160})')
closed_q=0; unfix=0; rows_fix=[]; rows_nofix=[]
for r in rows:
    q={"id":r["id"],"resource_id":r["resource_id"],"stem":r["stem"],"options":r["options"],
       "answer":r["answer"],"analysis":r["analysis"]}
    hits=[f for f in ('stem','options','answer','analysis') if "【IMG:" in (r[f] or "") and len(HEAD.findall(r[f]))>len(IMG_OK.findall(r[f]))]
    if not hits: continue
    md=os.path.join(MED,str(r["resource_id"]))
    fixed=False; still=[]
    for f in hits:
        nv,k=img_guard.close_heads(r[f],md)
        if k: fixed=True
        if len(HEAD.findall(nv))>len(IMG_OK.findall(nv)): still.append(f)
    if fixed: closed_q+=1; rows_fix.append((r["id"],r["resource_id"],hits))
    if still: unfix+=1; rows_nofix.append((r["id"],r["resource_id"],still))
print("可闭合题:",closed_q," 仍断头(真丢失):",unfix)
print("可闭合样例:",rows_fix[:8])
print("真丢失:")
for x in rows_nofix[:15]: print("  ",x)
con.close()
