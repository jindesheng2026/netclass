# -*- coding: utf-8 -*-
# D520-H 答案空壳漏网
import sqlite3, os, sys, re, random, collections
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("SELECT id,resource_id,seq,qtype,stem,options,answer,analysis FROM questions WHERE pickable=1").fetchall()
IMG=qa.IMG_RE
CN=re.compile(r'[一-鿿]')
NUM=re.compile(r'[0-9A-Za-z]')
# 纯虚词/连接词/标点壳
SHELL_WORD=re.compile(r'^(解|答|所以|因为|已知|设|当|为|是|的|即|则|故|∵|∴|又|由|代入|化简|计算|证明|根据|解得|略|√|×|对|错|正确|错误|是|否|真|假)+$')
PUNCT=re.compile(r'^[\s\.。，,；;：:、！!？?（）()\-—…·～~/|＋+×÷=≤≥<>]+$')
shell=[]
for r in rows:
    a=IMG.sub("",r["answer"] or "")
    na=qa._nz(a)
    if not na: continue
    if SHELL_WORD.match(na) or PUNCT.match(na):
        # 排除 judge 合法判断词
        if r["qtype"]=="judge" and na in ("√","×","对","错","正确","错误","是","否"): continue
        shell.append(r)
print("答案虚词/标点壳:",len(shell),dict(collections.Counter(r["qtype"] for r in shell)))
random.seed(101)
for r in random.sample(shell,min(24,len(shell))):
    print("#%d [%s] 答:[%s] 解长:%d | %s"%(r["id"],r["qtype"],qa._nz(r["answer"]),len(r["analysis"] or ""),(r["stem"] or "").replace("\n"," ")[:34]))
con.close()
