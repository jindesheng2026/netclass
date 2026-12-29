# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, collections, random
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
smap={r[0]:(r[1] or "") for r in con.execute("SELECT id,subject FROM resources")}
rows=con.execute("SELECT id,resource_id,qtype,stem,options,answer,analysis,has_answer FROM questions WHERE pickable=1").fetchall()
shell=[];frag=[];paren=[];coord=[]
for r in rows:
    d=dict(r); d["_subject"]=smap.get(r["resource_id"],"")
    for flag,s,detail in qa.check_q(d):
        if flag!="stem_has_ans" or s!=2: continue
        na=qa._nz(r["answer"])
        stem=r["stem"] or ""
        item=(r["id"],r["qtype"],d["_subject"],len(qa._flat(stem)), "【IMG" in stem, bool((r["analysis"] or "").strip()), na, stem)
        if "空壳占位" in detail: shell.append(item)
        elif "符号塌陷残片" in detail: frag.append(item)
        elif "括号未闭" in detail: paren.append(item)
        elif "坐标残片" in detail: coord.append(item)
def stat(name,L):
    short=[x for x in L if x[3]<10]
    noimg=[x for x in L if not x[4]]
    noanl=[x for x in L if not x[5]]
    print("%-12s n=%4d 题干<10字 %3d  无图 %4d  无解析 %4d"%(name,len(L),len(short),len(noimg),len(noanl)))
stat("空壳",shell);stat("塌陷残片",frag);stat("括号未闭",paren);stat("坐标残片",coord)
print("\n--- 空壳·题干短/无图 抽样 ---")
random.seed(13)
pool=[x for x in shell if x[3]<12]
for x in random.sample(pool,min(10,len(pool))):
    print("  #%d [%s|%s] 干%d字 图%d 析%d 答:%s | %s"%(x[0],x[1],x[2],x[3],x[4],x[5],x[6][:12],x[7].replace("\n"," ")[:26]))
con.close()
