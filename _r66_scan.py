# -*- coding: utf-8 -*-
import sqlite3, os, sys, csv, re
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900); c.execute("PRAGMA busy_timeout=900000")
rows=c.execute("""SELECT id,resource_id,seq,qtype,stem,options,answer,analysis,pickable,is_final
 FROM questions WHERE pickable=1""").fetchall()
print("pickable 题:",len(rows))
sig={"A_选择混填空下划线":[], "B_填空带选项":[], "C_题干双选择问号":[], "D_末尾混小节段名":[]}
seg_names=["能力提升全练","基础过关全练","素养探究全练","拓展提升全练","全练全测","能力提升","基础过关"]
for qid,rid,seq,qt,stem,opts,ans,ana,pk,fin in rows:
    stem=stem or ""; opts=opts or ""
    if qt in ("choice","multi","judge") and re.search(r'_{3,}',stem):
        sig["A_选择混填空下划线"].append((qid,rid,seq,qt,stem[:60]))
    if qt=="fill" and opts.strip() not in ("","[]","null","None"):
        sig["B_填空带选项"].append((qid,rid,seq,qt,opts[:60]))
    if stem.count("()")>=2 or stem.count("（）")>=2:
        sig["C_题干双选择问号"].append((qid,rid,seq,qt,stem[:60]))
    for fld,name in ((ans,"answer"),(ana,"analysis")):
        fld=fld or ""
        tail=fld.strip()[-12:]
        if any(sn in tail for sn in seg_names):
            sig["D_末尾混小节段名"].append((qid,rid,seq,qt,name,tail))
            break
for k,v in sig.items():
    print(k, len(v))
with open(r"data\export\题段切分缺陷候选_20261216.csv","w",encoding="utf-8-sig",newline="") as f:
    w=csv.writer(f); w.writerow(["信号","题id","卷id","seq","题型","截"])
    for k,v in sig.items():
        for x in v:
            w.writerow([k]+list(x))
c.close()
