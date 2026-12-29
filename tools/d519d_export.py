# -*- coding: utf-8 -*-
# D519-D dry 导出：答案标签/卷名剥离候选清单 + 抽样核对
import sqlite3, os, sys, re, random, csv, collections
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
EXP=os.path.join(ROOT,"data","export")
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
    if not na or na in qa._ANS_GENERIC: return 1
    if not qa._ANSWER_SHELL_LBL.sub("",na).strip(): return 1
    if qa._ANSWER_TAIL_FRAG.search(na) and not re.search(u"[0-9)）。°%]$",na): return 1
    if na.count("(")+na.count("（")!=na.count(")")+na.count("）"): return 1
    cm=qa._ANS_COORD_FRAG.match(na)
    if cm and (not cm.group(1) or not cm.group(2)): return 1
    if qa._ANS_RATIO_FRAG.match(na.strip()): return 1
    if len(na)<=1: return 1
    return 0

rows=con.execute("SELECT id,resource_id,qtype,stem,options,answer,analysis FROM questions WHERE pickable=1").fetchall()
good=[]; shell=0; paper=0; badbody=0
for r in rows:
    a=r["answer"] or ""
    if not (TAG.search(a) or (PAPER.search(a) and PAGE.search(a))): continue
    b=clean(a)
    t=IMG.sub("",b); t=re.sub(r"\s","",t)
    if len(t)<2: shell+=1; continue
    if TAG.search(b) or PAPER.search(b) or PAGE.search(b): paper+=1; continue
    if body_bad(b): badbody+=1; continue
    good.append((r,b))
print("干净可修:",len(good)," 空壳:",shell," 卷名残留:",paper," 主体坏:",badbody)
os.makedirs(EXP,exist_ok=True)
with open(os.path.join(EXP,"d519d_answer_tag.csv"),"w",newline="",encoding="utf-8-sig") as f:
    w=csv.writer(f); w.writerow(["qid","rid","qtype","answer_old","answer_new"])
    for r,b in good:
        w.writerow([r["id"],r["resource_id"],r["qtype"],(r["answer"] or ""),b])
random.seed(31)
print("\n-- 抽样 30 核对 --")
for r,b in random.sample(good,min(30,len(good))):
    print("\n#%d [%s] 析=%d"%(r["id"],r["qtype"],len(r["analysis"] or "")))
    print("  旧:",repr((r["answer"] or "")[:55]))
    print("  新:",repr(b[:45]))
con.close()
