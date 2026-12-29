# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, collections
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("SELECT id,resource_id,qtype,stem,answer,analysis FROM questions WHERE pickable=1").fetchall()
IMG=re.compile(u"【IMG:([^】]*)】"); STRIP=re.compile(u"[\\s．。；,、/：:（）()【】\\-—_=＋+×÷°%²³√|]")
def body(a): return STRIP.sub("",IMG.sub("",a or "")).strip()
short=[]; pureimg=[]; shell=0
for r in rows:
    b=body(r["stem"])
    if not b:
        if IMG.search(r["stem"] or ""): pureimg.append(r)
        else: shell+=1
        continue
    if len(b)<5: short.append((r["id"],r["qtype"],b,(r["stem"] or "")[:30]))
print("题干纯空壳(无图无字)",shell)
print("题干纯图(无文本)",len(pureimg))
print("题干<5字",len(short))
for x in short[:20]: print("  #%d [%s] 残:%s | %s"%(x[0],x[1],x[2],x[3]))
con.close()
