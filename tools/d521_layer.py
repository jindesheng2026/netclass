# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, random, collections
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
active_bad={x[0] for x in con.execute("SELECT qid FROM quality_flags WHERE active=1")}
old_sev1={x[0] for x in con.execute("SELECT qid FROM quality_flags WHERE active=0 AND sev=1")}
rows=con.execute("SELECT id,resource_id,qtype,answer,analysis,has_answer,stem FROM questions WHERE pickable=1 AND has_answer=0").fetchall()
IMG=re.compile(u"【IMG:([^】]*)】"); TAG=re.compile(u"^\\s*【(知识点|考点|难度|专题|详解|解答|分析|点评|方法|思路|点拨|标注)")
ANL=re.compile(u"解：|答：|证明：|∵|∴|根据|故答案为|本题|点评|【分析|【解答|【详解")
STRIP=re.compile(u"[\\s．。；,、/：:（）()【】\\-—_=＋+×÷°%²³√]")
def body(a): return STRIP.sub("",IMG.sub("",a or "")).strip()
def has_cn(b): return re.search(u"[一-龥]",b)
cand=[]
for r in rows:
    a=r["answer"] or ""; b=body(a)
    if not b or r["id"] in active_bad or r["id"] in old_sev1: continue
    if TAG.match(a) or ANL.search(a): continue
    if IMG.sub("",a).strip()=="": continue
    if a.count("(")+a.count("（")!=a.count(")")+a.count("）"): continue
    if re.search(u"[+\\-－−﹣×÷=≤≥＜＞/，,或]$",a) and not re.search(u"[0-9)）。°%]$",a): continue
    cand.append(r)
print("严格候选",len(cand),"qtype",dict(collections.Counter(x["qtype"] for x in cand)))
# fill 分层
fill=[x for x in cand if x["qtype"]=="fill"]
def layer(x):
    b=body(x["answer"])
    if re.match(u"^[0-9.°%π/±\\-]+$",b): return "纯数值"
    if not has_cn(b): return "字母/符号/坐标"
    if len(b)<=12: return "短中文短语"
    return "长中文串"
fl=collections.Counter(layer(x) for x in fill)
print("fill 分层",dict(fl))
random.seed(7)
for L in ["纯数值","字母/符号/坐标","短中文短语","长中文串"]:
    grp=[x for x in fill if layer(x)==L]
    print("---",L,len(grp))
    for x in random.sample(grp,min(5,len(grp))):
        print("   #%d 答:%s | 干:%s"%(x["id"],(x["answer"] or "")[:30],(x["stem"] or "").replace("\n"," ")[:28]))
solve=[x for x in cand if x["qtype"]=="solve"]
print("solve",len(solve)," 答案长度中位", sorted(len(body(x['answer'])) for x in solve)[len(solve)//2])
for x in random.sample(solve,min(8,len(solve))):
    print("   #%d 答:%s | 干:%s"%(x["id"],(x["answer"] or "")[:34],(x["stem"] or "").replace("\n"," ")[:24]))
con.close()
