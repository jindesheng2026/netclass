# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, json, random
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("SELECT id,resource_id,options,answer,stem FROM questions WHERE pickable=1 AND has_answer=0 AND qtype='choice'").fetchall()
IMG=re.compile(u"【IMG:([^】]*)】"); STRIP=re.compile(u"[\\s．。；,、/：:（）()【】\\-—_=＋+×÷°%²³√]")
def body(a): return STRIP.sub("",IMG.sub("",a or "")).strip()
pure=[]
for r in rows:
    if not re.match(u"^[A-D]$",body(r["answer"])): continue
    try: v=json.loads(r["options"] or "[]")
    except Exception: v=[]
    if isinstance(v,list) and len(v)==4 and any(not body(o) for o in v): pure.append(r)
print("纯图选项候选",len(pure))
for r in random.sample(pure,min(10,len(pure))):
    print(" #%d 答:%s 题干:%s"%(r["id"],r["answer"],(r["stem"] or "")[:42]))
# 题干空壳检查
shell=[r["id"] for r in pure if len(body(r["stem"]))<8]
print("题干<8字",len(shell),shell[:10])
con.close()
