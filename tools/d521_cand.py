# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, random, collections
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
active_bad={x[0] for x in con.execute("SELECT qid FROM quality_flags WHERE active=1")}
old_sev1={x[0] for x in con.execute("SELECT qid FROM quality_flags WHERE active=0 AND sev=1")}
rows=con.execute("SELECT id,resource_id,qtype,answer,analysis,has_answer,stem FROM questions WHERE pickable=1 AND has_answer=0").fetchall()
IMG=re.compile(u"【IMG:[^】]*】")
TAG=re.compile(u"^\\s*【(知识点|考点|难度|专题|详解|解答|分析|点评|方法|思路|点拨|标注|难度)")
ANL=re.compile(u"解：|答：|证明：|∵|∴|根据|故答案为|本题|点评|【分析|【解答|【详解")
STRIP=re.compile(u"[\\s．。；,、/：:（）()【】\\-—_=＋+×÷°%²³√]")
def body(a): return STRIP.sub("",IMG.sub("",a or "")).strip()
cand=[];reject=collections.Counter()
for r in rows:
    a=r["answer"] or ""; b=body(a)
    if not b: reject["空壳"]+=1; continue
    if r["id"] in active_bad: reject["active坏标"]+=1; continue
    if r["id"] in old_sev1: reject["旧sev1"]+=1; continue
    if TAG.match(a): reject["标签壳"]+=1; continue
    if ANL.search(a): reject["解析串入"]+=1; continue
    if IMG.sub("",a).strip()=="": reject["纯图答案"]+=1; continue
    if a.count("(")+a.count("（")!=a.count(")")+a.count("）"): reject["括号未闭"]+=1; continue
    if re.search(u"[+\\-－−﹣×÷=≤≥＜＞/，,或]$",a) and not re.search(u"[0-9)）。°%]$",a): reject["结尾悬空"]+=1; continue
    qt=r["qtype"]
    if qt=="choice":
        if not re.match(u"^[A-G]$",b): reject["choice非单字母"]+=1; continue
    elif qt=="judge":
        if not re.match(u"^(√|×|对|错|正确|错误|T|F|true|false)$",b,re.I): reject["judge非对错"]+=1; continue
    else:
        if len(b)<2: reject["过短"]+=1; continue
    cand.append(r)
print("严格可翻候选",len(cand))
print("拒绝",dict(reject))
print("qtype",collections.Counter(x["qtype"] for x in cand))
random.seed(61)
for x in random.sample(cand,min(20,len(cand))):
    print("  #%d [%s] 答:%s | 干:%s"%(x["id"],x["qtype"],(x["answer"] or "")[:24],(x["stem"] or "").replace("\n"," ")[:26]))
con.close()
