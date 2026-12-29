# -*- coding: utf-8 -*-
import sqlite3, os, sys, csv, re
os.chdir(r"E:\jin\netclass"); sys.path.insert(0, r"E:\jin\netclass")
def toks(s): return sorted(re.findall(r'[−\-±≤≥<>]?[0-9A-Za-zπ√]+', s))

c=sqlite3.connect(r"data\app.db",timeout=900); c.execute("PRAGMA busy_timeout=900000")
rows=c.execute("""SELECT q.id,q.resource_id,r.subject,q.qtype,q.answer
 FROM questions q JOIN resources r ON r.id=q.resource_id
 WHERE q.has_answer=1 AND length(COALESCE(q.answer,''))>3""").fetchall()

out=r"E:\jin\netclass\data\export\答案重复去重_对照_20261216.csv"
pick=[]; weird=[]
for qid,rid,subj,qt,ans in rows:
    ans=ans or ""
    zh=len(re.findall(r'[\u4e00-\u9fff]',ans))
    if not ("/" in ans and "或" in ans and zh/len(ans)<0.3): continue
    parts=[x.strip() for x in ans.split("/") if x.strip()]
    if len(parts)==2 and "或" in parts[0] and toks(parts[0])==toks(parts[1]):
        new=parts[0]
        pick.append((qid,rid,subj,qt,ans,new))
        # 异常：第一段过短/不含数字字母/两段字符数差太多
        if len(new)<2 or not re.search(r'[0-9A-Za-z]',new) or abs(len(parts[0])-len(parts[1]))>6:
            weird.append((qid,ans,new))

with open(out,"w",encoding="utf-8-sig",newline="") as f:
    w=csv.writer(f); w.writerow(["题id","卷id","学科","题型","旧答案","去重后"])
    for x in pick: w.writerow(x)
print("A 候选:",len(pick),"  异常:",len(weird))
for w in weird[:20]: print("WEIRD",w)
print("->",out)
c.close()
