# -*- coding: utf-8 -*-
import sqlite3, os, sys, csv, re, json
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900); c.execute("PRAGMA busy_timeout=900000")
rows=c.execute("""SELECT id,resource_id,seq,qtype,stem,options,answer,analysis,images,pickable FROM questions""").fetchall()
A=[]; B=[]; C=[]
for qid,rid,seq,qt,stem,opts,ans,ana,img,pk in rows:
    stem=stem or ""; blob=stem+"\n"+(ana or "")
    # A: 判断/选择 题干含两个以上“如果”（并入两题）
    if qt in ("judge","choice") and stem.count("如果")>=2:
        A.append((qid,rid,seq,qt,pk,stem[:150].replace("\n"," ")))
    # B: 水印字样
    if "ZXXK" in blob or "学科网" in blob or "来自学科" in blob:
        B.append((qid,rid,seq,qt,pk,"水印字样",stem[:120].replace("\n"," ")))
    # C: 题干中段裸题号残行 “10 【IMG…】 .如果”
    if re.search(r"\n\s*\d{1,2}\s*【IMG:[^】]+】\s*\.?\s*如果", stem):
        C.append((qid,rid,seq,qt,pk,"题号残行",stem[:150].replace("\n"," ")))
print("A 两如果并入:",len(A)," B 水印字样:",len(B)," C 题号残行:",len(C))
with open(r"data\export\判断题并入残文候选_20261216.csv","w",encoding="utf-8-sig",newline="") as f:
    w=csv.writer(f); w.writerow(["信号","题id","卷id","seq","题型","pk","截"])
    for tag,dat in [("A两如果",A),("B水印",B),("C题号残行",C)]:
        for e in dat: w.writerow([tag,e[0],e[1],e[2],e[3],e[4],e[5]])
for name,dat in [("A",A),("B",B),("C",C)]:
    print("----",name)
    for e in dat[:5]: print("  #",e[0],"seq",e[2],e[3],"pk",e[4],"|",e[5][:80])
c.close()
