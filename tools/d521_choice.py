# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, random, collections, json
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
active_bad={x[0] for x in con.execute("SELECT qid FROM quality_flags WHERE active=1")}
old_sev1={x[0] for x in con.execute("SELECT qid FROM quality_flags WHERE active=0 AND sev=1")}
rows=con.execute("SELECT id,resource_id,qtype,stem,options,answer,analysis,has_answer,stem FROM questions WHERE pickable=1 AND has_answer=0 AND qtype='choice'").fetchall()
IMG=re.compile(u"【IMG:[^】]*】"); STRIP=re.compile(u"[\\s．。；,、/：:（）()【】\\-—_=＋+×÷°%²³√]")
def body(a): return STRIP.sub("",IMG.sub("",a or "")).strip()
def opt_n(o):
    try:
        v=json.loads(o or "[]")
        return len(v) if isinstance(v,list) else 0
    except Exception: return -1
ok=[];noopt=[]
for r in rows:
    b=body(r["answer"])
    if not re.match(u"^[A-G]$",b): continue
    if r["id"] in active_bad or r["id"] in old_sev1: continue
    n=opt_n(r["options"])
    (ok if n>=2 else noopt).append((r["id"],n,b,(r["stem"] or ""),(r["options"] or "")))
print("choice 单字母候选",len(ok)+len(noopt)," 选项齐全(>=2)",len(ok)," 选项空/坏",len(noopt))
print("选项数分布",collections.Counter(x[1] for x in ok))
random.seed(63)
print("\n--- 齐全抽样 ---")
for x in random.sample(ok,min(10,len(ok))):
    print("  #%d opts=%d 答:%s | %s"%(x[0],x[1],x[2],x[3].replace("\n"," ")[:28]))
print("\n--- 选项空抽样 ---")
for x in random.sample(noopt,min(8,len(noopt))):
    print("  #%d opts=%d 答:%s opt=%s | %s"%(x[0],x[1],x[2],x[4][:16],x[3].replace("\n"," ")[:24]))
con.close()
