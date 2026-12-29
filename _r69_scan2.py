# -*- coding: utf-8 -*-
import sqlite3, os, sys, csv, re
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900); c.execute("PRAGMA busy_timeout=900000")
rows=c.execute("""SELECT id,resource_id,seq,qtype,answer,pickable,has_answer FROM questions""").fetchall()
out=[]
# 斜杠后紧跟换行再接纯数字（竖排分式分子/分母错位）
pat=re.compile(r"[0-9.]+\s*/\s*\n\s*[0-9]+")
for qid,rid,seq,qt,ans,pk,ha in rows:
    if not ans: continue
    if pat.search(ans):
        out.append((qid,rid,seq,qt,pk,ha,ans[:120].replace("\n","⏎")))
print("硬候选:",len(out))
import collections
print("题型:",collections.Counter(o[3] for o in out),"pk:",collections.Counter(o[4] for o in out))
with open(r"data\export\答案分式错位候选_20261216.csv","w",encoding="utf-8-sig",newline="") as f:
    w=csv.writer(f); w.writerow(["题id","卷id","seq","题型","pk","ha","答案截"])
    w.writerows(out)
for e in out[:25]: print(f"#{e[0]} seq{e[2]} {e[3]} pk{e[4]} | {e[6][:70]}")
c.close()
