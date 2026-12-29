# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, collections, json
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
active_bad={x[0] for x in con.execute("SELECT qid FROM quality_flags WHERE active=1")}
old_sev1={x[0] for x in con.execute("SELECT qid FROM quality_flags WHERE active=0 AND sev=1")}
rows=con.execute("SELECT id,options,answer FROM questions WHERE pickable=1 AND has_answer=0 AND qtype='choice'").fetchall()
IMG=re.compile(u"【IMG:[^】]*】"); STRIP=re.compile(u"[\\s．。；,、/：:（）()【】\\-—_=＋+×÷°%²³√]")
def body(a): return STRIP.sub("",IMG.sub("",a or "")).strip()
letters=collections.Counter(); range_bad=[]
for r in rows:
    b=body(r["answer"])
    if not re.match(u"^[A-G]$",b): continue
    if r["id"] in active_bad or r["id"] in old_sev1: continue
    letters[b]+=1
    if b not in "ABCD": range_bad.append((r["id"],b))
print("字母分布",dict(letters),"越界(非ABCD)",len(range_bad))
print(range_bad[:10])
con.close()
