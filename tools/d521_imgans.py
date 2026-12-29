# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, collections
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("SELECT id,resource_id,qtype,answer,stem FROM questions WHERE pickable=1 AND has_answer=1").fetchall()
IMG=re.compile(u"【IMG:([^】]*)】"); STRIP=re.compile(u"[\\s．。；,、/：:（）()【】\\-—_=＋+×÷°%²³√]")
def body(a): return STRIP.sub("",IMG.sub("",a or "")).strip()
pure=[]; nimg=0
for r in rows:
    a=r["answer"] or ""
    if IMG.sub("",a).strip()=="":
        fns=IMG.findall(a)
        if fns: pure.append((r,fns))
print("ha=1 纯图答案",len(pure))
ok=0;miss=[];stem_shell=0
for r,fns in pure:
    bad=[f for f in fns if not os.path.exists(os.path.join(ROOT,"data","media",str(r["resource_id"]),f))]
    if not body(r["stem"]): stem_shell+=1
    if bad: miss.append((r["id"],r["resource_id"],bad[:2]))
    else: ok+=1
print("图全落地",ok," 缺图",len(miss)," 题干空壳",stem_shell)
for x in miss[:10]: print("  缺图 #%d rid=%s %s"%(x[0],x[1],x[2]))
con.close()
