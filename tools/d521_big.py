# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, json, collections
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
tot=con.execute("SELECT COUNT(*) n FROM questions").fetchone()["n"]
pool=con.execute("SELECT COUNT(*) n FROM questions WHERE pickable=1").fetchone()["n"]
ha0=con.execute("SELECT COUNT(*) n FROM questions WHERE pickable=1 AND has_answer=0").fetchone()["n"]
ha1=con.execute("SELECT COUNT(*) n FROM questions WHERE pickable=1 AND has_answer=1").fetchone()["n"]
print("总",tot,"在池",pool,"ha=1",ha1,"ha=0",ha0)
# ha=0 答案字段有值 vs 空壳
rows=con.execute("SELECT id,qtype,answer,analysis FROM questions WHERE pickable=1 AND has_answer=0").fetchall()
IMG=re.compile(u"【IMG:[^】]*】"); STRIP=re.compile(u"[\\s．。；,、/：:（）()【】\\-—_=＋+×÷°%²³√]")
def body(a): return STRIP.sub("",IMG.sub("",a or "")).strip()
v=collections.Counter(); shell=0; pureimg=0; by_q=collections.Counter()
for r in rows:
    b=body(r["answer"])
    if not b: shell+=1; continue
    if IMG.sub("",r["answer"] or "").strip()=="": pureimg+=1; continue
    v[r["qtype"]]+=1
print("ha=0 有文本值",sum(v.values())," 纯图答案",pureimg," 空壳/残片",shell)
print("有值按题型",dict(v))
con.close()
