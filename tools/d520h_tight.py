# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, random, collections
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("SELECT id,resource_id,seq,qtype,stem,options,answer,analysis FROM questions WHERE pickable=1").fetchall()
IMG=qa.IMG_RE
LEAD=re.compile(r'^(解|答|为|设|即|则|故|由|代入|化简)$')
JUDGE_HINT=re.compile(r'判断|对错|正确|错误|命题|真假|√|×|平行|（\s*）|\(\s*\)')
tight=[]
for r in rows:
    a=IMG.sub("",r["answer"] or "")
    na=qa._nz(a)
    if not na or not LEAD.match(na): continue
    alen=len(qa._flat(r["analysis"] or ""))
    tight.append((r,alen))
print("开头虚词壳:",len(tight))
print("解析空短(<20):",sum(1 for _,x in tight if x<20)," 解析有论述:",sum(1 for _,x in tight if x>=20))
short=[(r,x) for r,x in tight if x<20]
random.seed(113)
for r,alen in random.sample(short,min(24,len(short))):
    print("#%d [%s] 答:[%s] 解长:%d 判断题:%s | %s"%(r["id"],r["qtype"],qa._nz(r["answer"]),alen,JUDGE_HINT.search(r["stem"] or "") is not None,(r["stem"] or "").replace("\n"," ")[:32]))
con.close()
