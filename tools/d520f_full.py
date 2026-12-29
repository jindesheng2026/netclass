# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, json
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("SELECT id,resource_id,seq,qtype,stem,options,answer,analysis FROM questions WHERE pickable=1").fetchall()
IMG=qa.IMG_RE
LETTER=re.compile(r'^[A-E]$')
MARK=re.compile(r'(?<![A-Za-z])([A-E])\s*[．.、:：]')
full=[]
for r in rows:
    a=IMG.sub("",qa._nz(r["answer"] or "")).strip()
    if r["qtype"] in ("solve","fill","judge") and LETTER.match(a):
        try: opts=json.loads(r["options"] or "[]")
        except Exception: opts=[]
        if isinstance(opts,list) and len(opts)>=2: continue
        s=r["stem"] or ""; ms=list(MARK.finditer(s))
        if len(ms)<2: continue
        seg={}
        for i,m in enumerate(ms):
            end=ms[i+1].start() if i+1<len(ms) else len(s)
            seg[m.group(1)]=re.sub(r'\s+','',IMG.sub('',s[m.end():end]))
        if all(seg.get(k) for k in "ABCD"): full.append((r,seg))
print("四段齐全:",len(full))
for r,seg in full:
    print("\n#%d rid=%s [%s] 答:[%s]"%(r["id"],r["resource_id"],r["qtype"],qa._nz(r["answer"])))
    print("  干:",(r["stem"] or "").replace("\n"," ")[:50])
    for k in "ABCD": print("   %s: %s"%(k,seg[k][:26]))
con.close()
