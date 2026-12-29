# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, json, collections
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
active_bad={x[0] for x in con.execute("SELECT qid FROM quality_flags WHERE active=1")}
old_sev1={x[0] for x in con.execute("SELECT qid FROM quality_flags WHERE active=0 AND sev=1")}
rows=con.execute("SELECT id,resource_id,options,answer,stem FROM questions WHERE pickable=1 AND has_answer=0 AND qtype='choice'").fetchall()
IMG=re.compile(u"【IMG:([^】]*)】"); STRIP=re.compile(u"[\\s．。；,、/：:（）()【】\\-—_=＋+×÷°%²³√]")
def body(a): return STRIP.sub("",IMG.sub("",a or "")).strip()
def imgfns(a): return IMG.findall(a or "")
def media_ok(rid,fn):
    p=os.path.join(ROOT,"data","media",str(rid),fn)
    return os.path.exists(p)
pure_img=[]; text_opt=[]
for r in rows:
    b=body(r["answer"])
    if not re.match(u"^[A-D]$",b): continue
    if r["id"] in active_bad or r["id"] in old_sev1: continue
    try: v=json.loads(r["options"] or "[]")
    except Exception: v=[]
    if not isinstance(v,list) or len(v)!=4: continue
    empt=[i for i,o in enumerate(v) if not body(o)]
    if empt:
        pure_img.append((r["id"],r["resource_id"],v,r["stem"]))
    else:
        text_opt.append(r["id"])
print("纯图/混图选项",len(pure_img)," 文本选项",len(text_opt))
# 核纯图选项文件落地
allok=0; miss=[]; mixed=[]
for qid,rid,v,stem in pure_img:
    fns=[]
    for o in v: fns+=imgfns(o)
    if not fns: mixed.append((qid,"无IMG槽",str(v)[:50])); continue
    bad=[f for f in fns if not media_ok(rid,f)]
    if bad: miss.append((qid,rid,bad))
    else: allok+=1
print("纯图选项图全落地",allok," 缺图",len(miss)," 槽异常",len(mixed))
for x in miss[:8]: print("  缺图 #%d rid=%s %s"%(x[0],x[1],x[2][:3]))
for x in mixed[:8]: print("  异常 #%d %s"%(x[0],x[1]))
con.close()
