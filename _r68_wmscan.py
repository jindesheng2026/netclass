# -*- coding: utf-8 -*-
import sqlite3, os, sys, csv, re
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900); c.execute("PRAGMA busy_timeout=900000")
rows=c.execute("""SELECT id,resource_id,seq,qtype,stem,options,answer,analysis,pickable,has_answer FROM questions""").fetchall()
out=[]
pat=re.compile(r"学科网|ZXXK|zxxk|\[来源[:：]|来源[:：]")
for qid,rid,seq,qt,stem,opts,ans,ana,pk,ha in rows:
    for fld,txt in [("stem",stem),("options",opts),("answer",ans),("analysis",ana)]:
        if not txt: continue
        for m in pat.finditer(txt):
            s=max(0,m.start()-20); e=min(len(txt),m.end()+20)
            ctx=txt[s:e].replace("\n"," ")
            # 行内 vs 整行：上下文是否整行都是水印
            out.append((fld,qid,rid,seq,qt,pk,ha,m.group(0),ctx))
            break  # 每题每字段记一次
print("命中题-字段:",len(out))
import collections
print("字段分布:",collections.Counter(o[0] for o in out))
print("词分布:",collections.Counter(o[7] for o in out))
with open(r"data\export\学科网水印残留候选_20261216.csv","w",encoding="utf-8-sig",newline="") as f:
    w=csv.writer(f); w.writerow(["字段","题id","卷id","seq","题型","pk","ha","命中","上下文"])
    w.writerows(out)
for o in out[:15]: print(o[0],"#",o[1],o[4],"pk",o[5],"|",o[7],"|",o[8][:70])
c.close()
