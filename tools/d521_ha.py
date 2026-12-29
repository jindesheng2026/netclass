# -*- coding: utf-8 -*-
import sqlite3, os, sys, collections, random
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
# 答案实质内容：去空白/标点/IMG/占位标号
import re
def nz(a):
    a=a or ""
    a=re.sub(u"【IMG:[^】]*】","",a)
    a=re.sub(u"[(（]\\s*[1-9]\\s*[)）]","",a)
    return re.sub(u"[\\s．。；,、/：:（）()【】\\-—_=＋+×÷°%]","",a).strip()
rows=con.execute("SELECT id,resource_id,qtype,answer,analysis,has_answer,stem FROM questions WHERE pickable=1").fetchall()
m1=[];m0=[]
for r in rows:
    has=bool(r["has_answer"])
    body=bool(nz(r["answer"]))
    if has and not body: m1.append(r)
    elif (not has) and body: m0.append(r)
print("在池",len(rows))
print("has_answer=1 但答案空/壳:",len(m1))
print("has_answer=0 但答案有值:",len(m0))
for name,L in (("m1",m1),("m0",m0)):
    print("\n---",name,"qtype",collections.Counter(x["qtype"] for x in L),"---")
    random.seed(51)
    for x in random.sample(L,min(8,len(L))):
        print("  #%d [%s] ha=%s 答:%s | 干:%s"%(x["id"],x["qtype"],x["has_answer"],(x["answer"] or "")[:18],(x["stem"] or "").replace("\n"," ")[:30]))
con.close()
