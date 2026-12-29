# -*- coding: utf-8 -*-
import sqlite3, os, sys, collections, random, re
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
smap={r[0]:(r[1] or "") for r in con.execute("SELECT id,subject FROM resources")}
rows=con.execute("SELECT id,resource_id,qtype,stem,options,answer,analysis,has_answer FROM questions WHERE pickable=1").fetchall()
frag=[];ratio=[];shell=[];paren=[];coord=[]
CMP=re.compile(u'^[＞＜=≥≤<>√×√、,，;；。 ]+$')
ENG=set(u"to up off add put get got rise on in out be do go on away back up down in on at for of with and but not no yes do does did have has had will would can could should may might must".split())
for r in rows:
    d=dict(r); d["_subject"]=smap.get(r["resource_id"],"")
    for flag,s,detail in qa.check_q(d):
        if flag!="stem_has_ans" or s!=2: continue
        na=qa._nz(r["answer"])
        if "符号塌陷残片" in detail:
            pure_cmp=bool(CMP.match(na))
            frag.append((r["id"],r["qtype"],d["_subject"],pure_cmp,na,(r["stem"] or "")))
        elif "比例式碎片" in detail:
            parts=na.split()
            eng=bool(parts) and all(p.lower() in ENG for p in parts)
            ratio.append((r["id"],r["qtype"],d["_subject"],eng,na,(r["stem"] or "")))
        elif "空壳占位" in detail: shell.append((r["id"],r["qtype"],na,(r["stem"] or "")))
        elif "括号未闭" in detail: paren.append((r["id"],r["qtype"],d["_subject"],na,(r["stem"] or "")))
        elif "坐标残片" in detail: coord.append((r["id"],na))
print("符号塌陷残片 %d  其中纯比较序列误报 %d (%.0f%%)"%(len(frag),sum(x[3] for x in frag),100*sum(x[3] for x in frag)/max(1,len(frag))))
print("比例式碎片 %d  其中英语短语误报 %d (%.0f%%)"%(len(ratio),sum(x[3] for x in ratio),100*sum(x[3] for x in ratio)/max(1,len(ratio))))
print("空壳 %d  括号未闭 %d  坐标残片 %d"%(len(shell),len(paren),len(coord)))
print("\n--- 空壳抽样 ---")
random.seed(9)
for x in random.sample(shell,min(8,len(shell))):
    print("  #%d [%s] 答:%s | 干:%s"%(x[0],x[1],x[2][:16],x[3].replace("\n"," ")[:28]))
print("\n--- 括号未闭抽样 ---")
random.seed(11)
for x in random.sample(paren,min(10,len(paren))):
    print("  #%d [%s|%s] 答:%s | 干:%s"%(x[0],x[1],x[2],x[3][:18],x[4].replace("\n"," ")[:28]))
print("\n--- 塌陷残片·非纯比较 抽样 ---")
random.seed(3); non=[x for x in frag if not x[3]]
for x in random.sample(non,min(10,len(non))):
    print("  #%d [%s|%s] 答:%s | 干:%s"%(x[0],x[1],x[2],x[4][:18],x[5].replace("\n"," ")[:28]))
print("\n--- 比例碎片·非英语 抽样 ---")
random.seed(5); non2=[x for x in ratio if not x[3]]
for x in random.sample(non2,min(10,len(non2))):
    print("  #%d [%s|%s] 答:%s | 干:%s"%(x[0],x[1],x[2],x[4][:18],x[5].replace("\n"," ")[:28]))
con.close()
