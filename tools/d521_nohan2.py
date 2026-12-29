# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, collections, random
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
subj=qa._subject_map(con)
rows=con.execute("SELECT id,resource_id,qtype,stem,answer,analysis,options FROM questions WHERE pickable=1").fetchall()
IMG=re.compile(u"【IMG:([^】]*)】")
HAN=re.compile(u"[一-龥]")
WORD=re.compile(u"[A-Za-z]{3,}")
STRIP=re.compile(u"[\\s_＿．。；,、/：:（）()【】\\-—=＋+×÷°%²³√|0-9A-Za-z.·]")
cand=[]
for r in rows:
    s=r["stem"] or ""
    if IMG.search(s): continue
    if HAN.search(s): continue
    if WORD.search(s): continue  # 外语题
    rest=STRIP.sub("",s)
    if rest: continue
    cand.append(r)
print("收紧后纯符号/线/括号空壳候选",len(cand))
print("学科",dict(collections.Counter(subj.get(r["resource_id"],"?") for r in cand)))
print("题型",dict(collections.Counter(r["qtype"] for r in cand)))
for x in cand:
    print("  #%d [%s|%s] ans=%s | [%s]"%(x["id"],x["qtype"],subj.get(x["resource_id"],"?"),"有" if (x["answer"] or "").strip() else "空",(x["stem"] or "")[:36]))
con.close()
