# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, random, collections
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("SELECT id,resource_id,seq,qtype,stem,options,answer,analysis FROM questions WHERE pickable=1").fetchall()
IMG=qa.IMG_RE
CN=re.compile(r'[一-鿿]')
# 重复标点/比较符/点线长串
REPEAT=re.compile(r'^([\.．·,，、\-—_/<>＜＞=≤≥+×÷ ])\1{4,}$')
rpt=[]
for r in rows:
    s=IMG.sub("",r["stem"] or "").strip()
    core=re.sub(r'[\s（）()【】［\[\]]','',s)
    if CN.search(core) or REPEAT.search(core) is None and not REPEAT.match(core):
        # 重新判断
        pass
    if REPEAT.match(core):
        rpt.append(r)
print("重复符号长串碎片:",len(rpt),dict(collections.Counter(r["qtype"] for r in rpt)))
print("答案空:",sum(1 for r in rpt if not qa._nz(IMG.sub("",r["answer"] or ""))))
random.seed(163)
for r in random.sample(rpt,min(20,len(rpt))):
    print("#%d [%s] 答:[%s] 解长:%d | %s"%(r["id"],r["qtype"],qa._nz(r["answer"])[:10],len(r["analysis"] or ""),(r["stem"] or "").replace("\n"," ")[:34]))
con.close()
