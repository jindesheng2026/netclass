# -*- coding: utf-8 -*-
# D520-E 收紧：称图且题干/选项/解析全无图
import sqlite3, os, sys, re, random, collections
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("SELECT id,resource_id,seq,qtype,stem,options,answer,analysis FROM questions WHERE pickable=1").fetchall()
IMG=qa.IMG_RE
REF=re.compile(r'如图|下图|上图|右图|左图|图中|见图|图所示|图\d|坐标系如图|示意图|如图所示|图①|图②|图1|图2')
SELF=re.compile(r'画出|作图|作示意图|作出|画出示意图|补全|补画|连线|连接下列|设计|请画')
EMPTY=re.compile(r'^\s*$|^(暂无|略|见解析|见详解|参考答案|省略|从略)$')
hit=[]
for r in rows:
    s=r["stem"] or ""; o=r["options"] or ""; an=r["analysis"] or ""
    if not REF.search(s): continue
    if SELF.search(s): continue
    if IMG.search(s) or IMG.search(o) or IMG.search(an): continue
    hit.append(r)
print("收紧后称图全无图:",len(hit))
print("题型:",dict(collections.Counter(r["qtype"] for r in hit)))
print("答案空/占位:",sum(1 for r in hit if EMPTY.match(qa._nz(r["answer"] or ""))))
random.seed(31)
for r in random.sample(hit,min(24,len(hit))):
    print("\n#%d [%s] 答:[%s]"%(r["id"],r["qtype"],qa._nz(r["answer"])[:10]))
    print("  干:",(r["stem"] or "").replace("\n"," ")[:66])
con.close()
