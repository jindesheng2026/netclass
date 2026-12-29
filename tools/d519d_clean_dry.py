# -*- coding: utf-8 -*-
# D519-D dry：答案标签/页脚净化可行性评估，不写库
import sqlite3, os, sys, re, random
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
TAG=re.compile(r"【\s*(?:知识点|难度|解析|答案|考点|方法|题型|详解|思路)\s*】")
PAPER=re.compile(r"第[一二三四五六七八九十0-9]+章|提升卷|解析版|汇编|易错题|专题|期中|期末|月考|模拟|中考|练习\s*第")
PAGE=re.compile(r"页\s*第?\s*[0-9一二三四五六七八九十]*")
IMG=re.compile(r"【IMG:[^】]+】")

def clean(a):
    lines=(a or "").split("\n"); keep=[]
    for ln in lines:
        s=ln.strip()
        if not s: continue
        if TAG.match(s): continue
        if PAGE.search(s) and PAPER.search(s): continue
        keep.append(ln)
    body="\n".join(keep)
    body=TAG.sub("",body)
    return body

def valid(body):
    t=IMG.sub("",body)
    t=re.sub(r"\s","",t)
    return len(t)>=2

rows=con.execute("SELECT id,resource_id,qtype,answer,analysis FROM questions WHERE pickable=1").fetchall()
tag=[]
for r in rows:
    a=r["answer"] or ""
    if TAG.search(a) or (PAPER.search(a) and PAGE.search(a)):
        tag.append(r)
fix=[]; shell=[]
for r in tag:
    b=clean(r["answer"])
    (fix if valid(b) else shell).append((r,b))
print("命中标签/页脚:",len(tag))
print("可净化(剥后有主体):",len(fix)," 空壳留档:",len(shell))
random.seed(13)
print("\n-- 可净化抽样 16 --")
for r,b in random.sample(fix,min(16,len(fix))):
    print("\n#%d [%s] 析长=%d"%(r["id"],r["qtype"],len(r["analysis"] or "")))
    print("  原:",repr((r["answer"] or "")[:55]))
    print("  净:",repr(b[:45]))
print("\n-- 空壳抽样 10 --")
for r,b in random.sample(shell,min(10,len(shell))):
    print("  #%d 原:[%s] 净:[%s]"%(r["id"],(r["answer"] or "")[:30],b[:20]))
con.close()
