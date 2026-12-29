# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, random, json
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("SELECT id,resource_id,seq,qtype,stem,options,answer,analysis FROM questions WHERE pickable=1").fetchall()
IMG=qa.IMG_RE
LETTER=re.compile(r'^[A-E]$')
MARK=re.compile(r'(?<![A-Za-z])([A-E])\s*[．.、:：]')
by=[]
for r in rows:
    a=IMG.sub("",qa._nz(r["answer"] or "")).strip()
    if r["qtype"] in ("solve","fill","judge") and LETTER.match(a):
        try: opts=json.loads(r["options"] or "[]")
        except Exception: opts=[]
        if not (isinstance(opts,list) and len(opts)>=2): by.append(r)
full4=0; part=0
samples=[]
for r in by:
    s=r["stem"] or ""
    ms=list(MARK.finditer(s))
    if len(ms)<2: continue
    # 切段
    seg={}
    for i,m in enumerate(ms):
        end=ms[i+1].start() if i+1<len(ms) else len(s)
        seg[m.group(1)]=re.sub(r'\s+','',IMG.sub('',s[m.end():end]))
    n=sum(1 for k in "ABCD" if seg.get(k))
    if n>=4: full4+=1
    else: part+=1
    if len(samples)<20 and n<4: samples.append((r["id"],r["qtype"],n,seg))
print("含标记 560 子集：A-D四段齐全:",full4," 缺段:",part)
for id_,qt,n,seg in samples:
    print("\n#%d [%s] 段数=%d"%(id_,qt,n))
    for k,v in seg.items(): print("   %s: %s"%(k,v[:30]))
con.close()
