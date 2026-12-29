# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, random, collections
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("SELECT id,resource_id,seq,qtype,stem,options,answer,analysis FROM questions WHERE pickable=1").fetchall()
IMG=qa.IMG_RE
LEAD=re.compile(r'^(解|答|为|设|即|则|故|由|代入|化简)$')
pure=[]; imgpref=[]
for r in rows:
    a=r["answer"] or ""
    has_img=bool(IMG.search(a))
    na=qa._nz(IMG.sub("",a))
    if not na or not LEAD.match(na): continue
    alen=len(qa._flat(r["analysis"] or ""))
    if alen>=20: continue
    (imgpref if has_img else pure).append(r)
print("解析空短开头虚词壳: 纯虚词(无图):",len(pure)," 解:图前缀型:",len(imgpref))
print("纯虚词题型:",dict(collections.Counter(r["qtype"] for r in pure)))
random.seed(127)
for r in random.sample(pure,min(20,len(pure))):
    print("#%d [%s] 答:[%s] 解长:%d | %s"%(r["id"],r["qtype"],qa._nz(r["answer"]),len(r["analysis"] or ""),(r["stem"] or "").replace("\n"," ")[:36]))
con.close()
