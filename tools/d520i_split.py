# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, random, collections
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("SELECT id,resource_id,seq,qtype,stem,options,answer,analysis FROM questions WHERE pickable=1").fetchall()
IMG=qa.IMG_RE
CN=re.compile(r'[一-鿿]')
PUNCT=re.compile(r'[\s\.。，,；;：:、！!？?（）()\-—…·～~/|＋+×÷=≤≥<>_＿\[\]【】"“”‘’＃#]')
QNUM=re.compile(r'^\d{1,3}\s*[．.、]?')
LABEL=re.compile(r'^[A-E](\s+[A-E])*$')
groups=collections.defaultdict(list)
for r in rows:
    s=IMG.sub("",r["stem"] or ""); core=PUNCT.sub("",s)
    if CN.search(core) or len(core)>=6: continue
    nimg=len(IMG.findall(r["stem"] or ""))
    if nimg>=1: g="图承载文字壳"
    elif QNUM.match(core) or LABEL.match(core): g="题号/标号残片"
    else: g="纯符号骨架"
    groups[g].append(r)
for g,rs in groups.items():
    ans_empty=sum(1 for r in rs if not qa._nz(IMG.sub("",r["answer"] or "")))
    print("%s: %d  答案空:%d"%(g,len(rs),ans_empty))
for g in ("题号/标号残片","纯符号骨架"):
    print("\n---",g,"---")
    for r in random.sample(groups[g],min(14,len(groups[g]))):
        print("#%d [%s] 答:[%s] | %s"%(r["id"],r["qtype"],qa._nz(r["answer"])[:10],(r["stem"] or "").replace("\n"," ")[:32]))
con.close()
