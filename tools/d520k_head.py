# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, random, collections
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("SELECT id,resource_id,seq,qtype,stem,options,answer,analysis FROM questions WHERE pickable=1").fetchall()
IMG_OK=re.compile(r'【IMG:([^】\n]{1,160})】')
HEAD=re.compile(r'【IMG:([^】\n]{0,160})')
bag=[]
for r in rows:
    q={"id":r["id"],"resource_id":r["resource_id"],"seq":r["seq"],"qtype":r["qtype"],
       "stem":r["stem"],"options":r["options"],"answer":r["answer"],"analysis":r["analysis"]}
    for flag,sev,detail in qa.check_q(q):
        if flag=="img_head":
            bag.append(r)
print("img_head 在池:",len(bag))
# 字段分布
def fieldbad(v):
    if "【IMG:" not in v: return None
    return len(HEAD.findall(v))-len(IMG_OK.findall(v))
fd=collections.Counter()
for r in bag:
    for f in ("stem","options","answer","analysis"):
        if fieldbad(r[f] or ""): fd[f]+=1
print("字段:",dict(fd))
random.seed(211)
for r in random.sample(bag,min(18,len(bag))):
    print("#%d rid=%s [%s]"%(r["id"],r["resource_id"],r["qtype"]))
    for f in ("stem","options","answer","analysis"):
        v=r[f] or ""
        if "【IMG:" in v:
            m=HEAD.search(v)
            print("   %s: …%s…"%(f,v[max(0,m.start()-10):m.end()+16].replace("\n"," ")))
con.close()
