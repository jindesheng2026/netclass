# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, collections, random
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("SELECT id,resource_id,qtype,stem,answer,analysis,options FROM questions WHERE pickable=1").fetchall()
IMG=re.compile(u"【IMG:([^】]*)】")
HAN=re.compile(u"[一-龥]")
# 剥填空线/括号/运算符/数字/字母/标点后剩什么
STRIP=re.compile(u"[\\s_＿．。；,、/：:（）()【】\\-—=＋+×÷°%²³√|0-9A-Za-z.·]")
cand=[]
for r in rows:
    s=r["stem"] or ""
    if IMG.search(s): continue  # 有图题合法
    if HAN.search(s): continue  # 有汉字非空壳
    rest=STRIP.sub("",s)
    if rest: continue  # 剥完还有未识别字符
    cand.append(r)
print("题干无汉字无图对象候选",len(cand))
print("按题型",dict(collections.Counter(x["qtype"] for x in cand)))
random.seed(11)
for x in random.sample(cand,min(25,len(cand))):
    print("  #%d [%s] ans=%s | stem=[%s]"%(x["id"],x["qtype"],"有" if (x["answer"] or "").strip() else "空",(x["stem"] or "")[:36]))
con.close()
