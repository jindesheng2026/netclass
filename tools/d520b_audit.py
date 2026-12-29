# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, json, random, collections
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("SELECT id,resource_id,seq,qtype,stem,options,answer,analysis FROM questions WHERE pickable=1 AND qtype IN ('choice','multi')").fetchall()
def opts(op):
    try:
        o=json.loads(op); return o if isinstance(o,list) else []
    except Exception: return []
IMG=qa.IMG_RE; TBL=re.compile(r'(\|\s*[^|]+\s*){3,}\|')
def core(o): return re.sub(r'[|\s．.、:：]','',IMG.sub('',str(o)))
bad=[]
for r in rows:
    o=opts(r["options"])
    if not (2<=len(o)<=6): continue
    oc=[core(x) for x in o]
    if not all(re.fullmatch(r'[A-D]',x) for x in oc if x): continue
    if not any(x in ('A','B','C','D') for x in oc): continue
    stem=r["stem"] or ""
    if TBL.search(stem) or len(IMG.findall(stem))>=len(o): bad.append(r)
qids=[r["id"] for r in bad]
print("命中:",len(qids))
ph=",".join("?"*len(qids))
fl=con.execute("SELECT qid,flag FROM quality_flags WHERE qid IN (%s) AND active=1"%ph,qids).fetchall()
print("已挂active:",len(fl),dict(collections.Counter(x["flag"] for x in fl)))
random.seed(31)
for r in random.sample(bad,30):
    o=opts(r["options"])
    print("\n#%d 答:[%s] 干:%s"%(r["id"],qa._nz(r["answer"])[:8],(r["stem"] or "").replace("\n"," ")[:70]))
con.close()
