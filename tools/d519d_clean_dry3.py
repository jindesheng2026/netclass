# -*- coding: utf-8 -*-
# D519-D dry v3：净化后无标签/卷名/页码残留才计入可修；卷名脚注含IMG的留档
import sqlite3, os, sys, re, random
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
TAG=re.compile(r"【\s*(?:知识点|难度|解析|答案|考点|方法|题型|详解|思路|点拨)\s*】")
PAPER=re.compile(r"第[一二三四五六七八九十0-9]+章|提升卷|解析版|汇编|易错题|专题|期中|期末|月考|模拟|中考|练习\s*第|分层练习|真题|通关|百练|专项训练")
PAGE=re.compile(r"页\s*第?\s*[0-9一二三四五六七八九十]*")
IMG=re.compile(r"【IMG:[^】]+】")
RESID=re.compile(r"答案】|解析】|知识点】|难度】")

def clean(a):
    keep=[]
    for ln in (a or "").split("\n"):
        s=ln.strip()
        if not s: continue
        if TAG.search(s): continue
        if PAGE.search(s) and PAPER.search(s): continue
        keep.append(ln)
    body="\n".join(keep)
    body=RESID.sub("",body)
    return body

def valid(body):
    t=IMG.sub("",body); t=re.sub(r"\s","",t)
    return len(t)>=2
def clean_ok(body):
    return not TAG.search(body) and not PAPER.search(body) and not PAGE.search(body)

rows=con.execute("SELECT id,resource_id,qtype,answer,analysis FROM questions WHERE pickable=1").fetchall()
tag=[r for r in rows if TAG.search(r["answer"] or "") or (PAPER.search(r["answer"] or "") and PAGE.search(r["answer"] or ""))]
fix=[]; shell=[]; paper_left=[]
for r in tag:
    b=clean(r["answer"])
    if not valid(b): shell.append((r,b))
    elif clean_ok(b): fix.append((r,b))
    else: paper_left.append((r,b))
print("命中:",len(tag))
print("干净可净化:",len(fix)," 空壳留档:",len(shell)," 卷名脚注残留留档:",len(paper_left))
random.seed(21)
print("\n-- 干净可净化抽样 16 --")
for r,b in random.sample(fix,min(16,len(fix))):
    print("  #%d [%s] 原:[%s] → 净:[%s]"%(r["id"],r["qtype"],(r["answer"] or "")[:34],b[:30]))
print("\n-- 卷名残留抽样 10 --")
for r,b in random.sample(paper_left,min(10,len(paper_left))):
    print("  #%d 净:[%s]"%(r["id"],b[:36]))
con.close()
