# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, collections, random
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("SELECT id,qtype,answer,stem FROM questions WHERE pickable=1 AND has_answer=0").fetchall()
IMG=re.compile(u"【IMG:([^】]*)】"); TAG=re.compile(u"^\\s*【(知识点|考点|难度|专题|详解|解答|分析|点评|方法|思路|点拨|标注)")
ANL=re.compile(u"解：|答：|证明：|∵|∴|根据|故答案为|本题|点评|【分析|【解答|【详解")
STRIP=re.compile(u"[\\s．。；,、/：:（）()【】\\-—_=＋+×÷°%²³√]")
def body(a): return STRIP.sub("",IMG.sub("",a or "")).strip()
JUDGE=re.compile(u"^(正确|错误|对|错|√|×|T|F|true|false)$",re.I)
grp=collections.Counter(); judge_hit=[]; other=[]
for r in rows:
    a=r["answer"] or ""; b=body(a)
    if not b or IMG.sub("",a).strip()=="" : continue
    if TAG.match(a) or ANL.search(a): continue
    if a.count("(")+a.count("（")!=a.count(")")+a.count("）"): continue
    if r["qtype"] not in ("fill","solve"): continue
    if JUDGE.match(b): judge_hit.append(r); grp["判断词错挂"]+=1
    else: other.append(r); grp["存疑答案"]+=1
print("分层",dict(grp))
random.seed(3)
for x in random.sample(judge_hit,min(6,len(judge_hit))):
    print(" 判断 #%d [%s] 答:%s | 干:%s"%(x["id"],x["qtype"],x["answer"],(x["stem"] or "").replace("\n"," ")[:24]))
for x in random.sample(other,min(8,len(other))):
    print(" 存疑 #%d [%s] 答:%s | 干:%s"%(x["id"],x["qtype"],(x["answer"] or "")[:22],(x["stem"] or "").replace("\n"," ")[:22]))
con.close()
