# -*- coding: utf-8 -*-
# D519-D dry v2：标签整行删除 + 卷名页码行删除 + 残标清理
import sqlite3, os, sys, re, random
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
TAG=re.compile(r"【\s*(?:知识点|难度|解析|答案|考点|方法|题型|详解|思路|点拨)\s*】")
PAPER=re.compile(r"第[一二三四五六七八九十0-9]+章|提升卷|解析版|汇编|易错题|专题|期中|期末|月考|模拟|中考|练习\s*第|分层练习|真题|通关|百练")
PAGE=re.compile(r"页\s*第?\s*[0-9一二三四五六七八九十]*")
IMG=re.compile(r"【IMG:[^】]+】")
RESID=re.compile(r"答案】|解析】|知识点】|难度】")

def clean(a):
    keep=[]
    for ln in (a or "").split("\n"):
        s=ln.strip()
        if not s: continue
        if TAG.search(s): continue                      # 标签整行删（含同行说明）
        if PAGE.search(s) and PAPER.search(s): continue  # 卷名页码行删
        keep.append(ln)
    body="\n".join(keep)
    body=RESID.sub("",body)
    return body

def valid(body):
    t=IMG.sub("",body); t=re.sub(r"\s","",t)
    return len(t)>=2

rows=con.execute("SELECT id,resource_id,qtype,answer,analysis FROM questions WHERE pickable=1").fetchall()
tag=[r for r in rows if TAG.search(r["answer"] or "") or (PAPER.search(r["answer"] or "") and PAGE.search(r["answer"] or ""))]
fix=[]; shell=[]
for r in tag:
    b=clean(r["answer"])
    (fix if valid(b) else shell).append((r,b))
print("命中:",len(tag)," 可净化:",len(fix)," 空壳:",len(shell))
random.seed(17)
print("\n-- 可净化抽样 18 --")
for r,b in random.sample(fix,min(18,len(fix))):
    print("\n#%d [%s] 析长=%d"%(r["id"],r["qtype"],len(r["analysis"] or "")))
    print("  原:",repr((r["answer"] or "")[:50]))
    print("  净:",repr(b[:42]))
con.close()
