# -*- coding: utf-8 -*-
import sqlite3, os, sys, csv
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900); c.execute("PRAGMA busy_timeout=900000")
rows=c.execute("""SELECT id,resource_id,seq,qtype,stem,options,answer,analysis,pickable,has_answer,is_final FROM questions""").fetchall()
hard=[]; suoluo=0; ccount=0
for qid,rid,seq,qt,stem,opts,ans,ana,pk,ha,fin in rows:
    blob="\n".join(x or "" for x in [stem,opts,ans,ana])
    if "ç" in blob: ccount+=1
    if "桫椤" in blob: suoluo+=1
    if "骣" in blob or "÷÷÷" in blob:
        hard.append((qid,rid,seq,qt,pk,ha,fin,("骣" if "骣" in blob else ""),("÷÷÷" if "÷÷÷" in blob else ""),blob[:180].replace("\n"," ")))
print("硬信号(骣/÷÷÷):",len(hard),"| 桫椤误伤:",suoluo,"| 含ç:",ccount)
with open(r"data\export\cmap分式乱码候选_20261216.csv","w",encoding="utf-8-sig",newline="") as f:
    w=csv.writer(f); w.writerow(["题id","卷id","seq","题型","pk","ha","fin","骣","÷÷÷","截"]); w.writerows(hard)
for e in hard: print(f"#{e[0]} rid{e[1]} seq{e[2]} {e[3]} pk{e[4]} | {e[9][:90]}")
c.close()
