# -*- coding: utf-8 -*-
import sqlite3, os, sys, csv, re
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900); c.execute("PRAGMA busy_timeout=900000")
rows=c.execute("""SELECT id,resource_id,seq,qtype,answer,analysis,pickable,has_answer FROM questions""").fetchall()
out=[]
pat=re.compile(r"[0-9.]+\s*/\s*\n|[0-9]+\s*/\s*[0-9]+\s*\n\s*[0-9]+")
for qid,rid,seq,qt,ans,ana,pk,ha in rows:
    if not ans: continue
    if "/" in ans and ("\n" in ans or pat.search(ans)):
        # 排除选项式/多问正常分式
        out.append((qid,rid,seq,qt,pk,ha,ans[:120].replace("\n","⏎")))
print("答案斜杠换行候选:",len(out))
with open(r"data\export\答案分式错位候选_20261216.csv","w",encoding="utf-8-sig",newline="") as f:
    w=csv.writer(f); w.writerow(["题id","卷id","seq","题型","pk","ha","答案截"])
    w.writerows(out)
for e in out[:20]: print(f"#{e[0]} seq{e[2]} {e[3]} pk{e[4]} | {e[6][:70]}")
c.close()
