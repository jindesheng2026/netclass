# -*- coding: utf-8 -*-
# D519-D dry v4：在干净可净化基础上，再剔除主体本身塌陷/空壳/残片
import sqlite3, os, sys, re, random, collections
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
        if TAG.search(s) or (PAGE.search(s) and PAPER.search(s)): continue
        keep.append(ln)
    body="\n".join(keep); body=RESID.sub("",body)
    return body

def body_bad(b):
    na=qa._nz(b)
    if not na: return "空"
    if na in qa._ANS_GENERIC: return "占位"
    if not qa._ANSWER_SHELL_LBL.sub("",na).strip(): return "空壳"
    if qa._ANSWER_TAIL_FRAG.search(na) and not re.search(u"[0-9)）。°%]$",na): return "尾残"
    if na.count("(")+na.count("（")!=na.count(")")+na.count("）"): return "括号未闭"
    cm=qa._ANS_COORD_FRAG.match(na)
    if cm and (not cm.group(1) or not cm.group(2)): return "坐标残"
    if qa._ANS_RATIO_FRAG.match(na.strip()): return "比例残"
    if len(na)<=1: return "单字"
    return ""

rows=con.execute("SELECT id,resource_id,qtype,answer,analysis FROM questions WHERE pickable=1").fetchall()
tag=[r for r in rows if TAG.search(r["answer"] or "") or (PAPER.search(r["answer"] or "") and PAGE.search(r["answer"] or ""))]
good=[]; bad=collections.Counter()
for r in tag:
    b=clean(r["answer"])
    t=IMG.sub("",b); t=re.sub(r"\s","",t)
    if len(t)<2: bad["空壳"]+=1; continue
    if TAG.search(b) or PAPER.search(b) or PAGE.search(b): bad["卷名残留"]+=1; continue
    k=body_bad(b)
    if k: bad[k]+=1; continue
    good.append((r,b))
print("命中:",len(tag)," 干净可修:",len(good)," 剔除:",dict(bad))
random.seed(29)
for r,b in random.sample(good,min(20,len(good))):
    print("  #%d [%s] 析=%d 原:[%s] → 净:[%s]"%(r["id"],r["qtype"],len(r["analysis"] or ""),(r["answer"] or "")[:32],b[:28]))
con.close()
