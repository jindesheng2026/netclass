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
bad_file=[]; ok=0; residual=[]
for r in rows:
    an=r["analysis"] or ""
    if "【IMG:" not in an: continue
    ok_n=len(IMG_OK.findall(an)); allh=len(HEAD.findall(an))
    if allh<=ok_n: continue
    d=os.path.join(MED,str(r["resource_id"]))
    nv,k=img_guard.close_heads(an,d)
    remain=len(HEAD.findall(nv))-len(IMG_OK.findall(nv))
    if remain>0:
        residual.append(r); continue
    # 校验闭合后所有文件名磁盘存在
    for fn in IMG_OK.findall(nv):
        if not os.path.exists(os.path.join(d,fn)):
            bad_file.append((r["id"],r["resource_id"],fn))
    if not bad_file or bad_file[-1][0]!=r["id"]: ok+=1
print("闭合且文件存在:",ok," 残留断头:",len(residual)," 闭合后文件缺失:",len(bad_file))
for x in bad_file[:15]: print("缺失:",x)
for r in residual:
    an=r["analysis"]; m=HEAD.search(an)
    print("\n#%d rid=%s [%s] 残留:[%s]"%(r["id"],r["resource_id"],r["qtype"],m.group(1) if m else ""))
    print("  ",an[max(0,m.start()-14):m.end()+20].replace("\n"," "))
con.close()
