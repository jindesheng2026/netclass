# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, random, collections
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
TAG=re.compile(r"【\s*(?:知识点|难度|解析|答案|考点|方法|题型|详解|思路|点拨)\s*】")
PAPER=re.compile(r"第[一二三四五六七八九十0-9]+章|提升卷|解析版|汇编|易错题|专题|期中|期末|月考|模拟|中考|练习\s*第|分层练习|真题|通关|百练|专项训练")
PAGE=re.compile(r"页\s*第?\s*[0-9一二三四五六七八九十]*")
IMG=re.compile(r"【IMG:[^】]+】")
def clean(a):
    keep=[]
    for ln in (a or "").split("\n"):
        s=ln.strip()
        if not s: continue
        if TAG.search(s) or (PAGE.search(s) and PAPER.search(s)): continue
        keep.append(ln)
    return "\n".join(keep)
rows=con.execute("SELECT id,resource_id,qtype,answer,analysis FROM questions WHERE pickable=1").fetchall()
tag=[r for r in rows if TAG.search(r["answer"] or "") or (PAPER.search(r["answer"] or "") and PAGE.search(r["answer"] or ""))]
roll=[]; shell=[]
for r in tag:
    b=clean(r["answer"]); t=IMG.sub("",b); t=re.sub(r"\s","",t)
    if len(t)<2: shell.append(r)
    elif TAG.search(b) or PAPER.search(b) or PAGE.search(b): roll.append(r)
print("卷名残留",len(roll)," 空壳",len(shell))
# 既有标
ids=[r["id"] for r in roll[:0]]
random.seed(61)
print("\n卷名残留样例:")
for r in random.sample(roll,15):
    fl=[x["flag"] for x in con.execute("SELECT flag FROM quality_flags WHERE qid=? AND active=1",(r["id"],))]
    print("  #%d [%s] 答:[%s] fl=%s"%(r["id"],r["qtype"],(r["answer"] or "")[:40],fl))
con.close()
