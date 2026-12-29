# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, collections
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
MED=os.path.join(ROOT,"data","media")
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("SELECT id,resource_id,seq,qtype,stem,options,answer,analysis FROM questions WHERE pickable=1").fetchall()
IMG_OK=re.compile(r'【IMG:([^】\n]{1,160})】')
HEAD=re.compile(r'【IMG:([^】\n]{0,160})')
uniq=0; multi=0; none=0; detail=[]
for r in rows:
    an=r["analysis"] or ""
    if "【IMG:" not in an: continue
    ok=len(IMG_OK.findall(an)); allh=len(HEAD.findall(an))
    if allh<=ok: continue
    d=os.path.join(MED,str(r["resource_id"]))
    files=os.listdir(d) if os.path.isdir(d) else []
    for m in HEAD.finditer(an):
        tok=m.group(1)
        if tok in [f for f in IMG_OK.findall(an)]: continue
        base=tok.split(".")[0]
        cands=[x for x in files if x.startswith(base)]
        if len(cands)==1: uniq+=1
        elif len(cands)>1: multi+=1; detail.append((r["id"],r["resource_id"],tok,cands[:4]))
        else: none+=1; detail.append((r["id"],r["resource_id"],tok,[]))
print("断头实例: 唯一找回:",uniq," 多候选:",multi," 无匹配:",none)
for x in detail[:15]: print(x)
con.close()
