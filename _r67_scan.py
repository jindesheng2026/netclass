# -*- coding: utf-8 -*-
import sqlite3, os, sys, csv, re
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900); c.execute("PRAGMA busy_timeout=900000")
bad=["骣","桫","÷÷÷"]
# ç 单列，数量可能大，先只统计
rows=c.execute("""SELECT id,resource_id,seq,qtype,stem,options,answer,analysis FROM questions""").fetchall()
out=[]; cnt={k:0 for k in bad+["ç"]}
for rid,qid,seq,qt,stem,opts,ans,ana in [(r[1],r[0],r[2],r[3],r[4],r[5],r[6],r[7]) for r in rows]:
    blob="\n".join(x or "" for x in [stem,opts,ans,ana])
    hits=set()
    for b in bad:
        if b in blob: hits.add(b)
    if "ç" in blob: hits.add("ç")
    if hits:
        for h in hits: cnt[h]+=1
        field="stem" if stem and any(b in stem for b in list(hits)) else ""
        out.append((qid,rid,seq,qt,"|".join(sorted(hits)),blob[:160].replace("\n"," ")))
print("命中题数:",len(out),"字符计数:",cnt)
with open(r"data\export\cmap分式乱码候选_20261216.csv","w",encoding="utf-8-sig",newline="") as f:
    w=csv.writer(f); w.writerow(["题id","卷id","seq","题型","命中","截"]); w.writerows(out)
# 抽样各特征
import collections
for h in bad+["ç"]:
    ex=[o for o in out if h in o[4]][:3]
    print("----",h)
    for e in ex: print("  #",e[0],"seq",e[2],"|",e[5][:100])
c.close()
