# -*- coding: utf-8 -*-
# D520-G IMG 断头未闭合
import sqlite3, os, sys, re, random, collections
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
MED=os.path.join(ROOT,"data","media")
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("SELECT id,resource_id,seq,qtype,stem,options,answer,analysis FROM questions WHERE pickable=1").fetchall()
IMG_OK=re.compile(r'【IMG:([^】\n]{1,160})】')
HEAD=re.compile(r'【IMG:([^】\n]{0,160})')
bad=[]
for r in rows:
    frag={}
    for f in ("stem","options","answer","analysis"):
        v=r[f] or ""
        if "【IMG:" not in v: continue
        ok=len(IMG_OK.findall(v)); allh=len(HEAD.findall(v))
        if allh>ok: frag[f]=allh-ok
    if frag: bad.append((r,frag))
print("断头 IMG 题数:",len(bad))
print("字段分布:",dict(collections.Counter(f for _,fr in bad for f in fr)))
# 磁盘可找回：断头残名是否能在 rid 目录模糊匹配
def rid_imgs(rid):
    d=os.path.join(MED,str(rid))
    return os.listdir(d) if os.path.isdir(d) else []
rec=0; norec=0
for r,fr in bad:
    im=rid_imgs(r["resource_id"])
    head=re.search(r'【IMG:([^\】\n]{0,60})',(r["stem"] or "")+(r["options"] or "")+(r["answer"] or "")+(r["analysis"] or ""))
    tok=head.group(1) if head else ""
    base=tok.split(".")[0][:12]
    ok = any(base and base in x for x in im) if base else False
    if ok: rec+=1
    else: norec+=1
print("磁盘可模糊找回:",rec," 不可找回:",norec)
random.seed(83)
for r,fr in random.sample(bad,min(18,len(bad))):
    print("\n#%d rid=%s [%s] 断头:%s"%(r["id"],r["resource_id"],r["qtype"],fr))
    for f in ("stem","options","answer","analysis"):
        v=r[f] or ""
        if "【IMG:" in v:
            m=HEAD.search(v)
            print("   %s: …%s…"%(f, v[max(0,m.start()-12):m.end()+14].replace("\n"," ")))
con.close()
