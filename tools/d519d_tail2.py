# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, random, collections
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
TAG=re.compile(r"【\s*(?:知识点|难度|解析|答案|考点|方法|题型|详解|思路|点拨)\s*】")
PAPER=re.compile(r"第[一二三四五六七八九十0-9]+章|提升卷|解析版|汇编|易错题|专题|期中|期末|月考|模拟|中考|分层练习|真题|通关|百练|专项训练|类题型突破|十大题型|新考法|考点专练|必刷|七年级|八年级|九年级|七上|七下|八上|八下|九上|九下|数学·|压轴题|^\s*[0-9]+\.[0-9]|【北师】|【人教版】")
PAGE=re.compile(r"页\s*第?\s*[0-9一二三四五六七八九十]*")
IMGLINE=re.compile(r"【IMG:[^】]+】")
PAGENUM=re.compile(r"^\s*[0-9]{1,3}\s*$")
SERIAL=re.compile(r"^\s*[0-9]{1,2}\s*[．.、]\s*$")
def tail_junk(s):
    if not s.strip(): return True
    if TAG.search(s) or PAGE.search(s) or PAPER.search(s): return True
    if PAGENUM.match(s) or SERIAL.match(s): return True
    if IMGLINE.sub("",s).strip()=="": return True
    return False
def strip_tail(ans):
    lines=(ans or "").split("\n"); cut=len(lines)
    for i in range(len(lines)-1,-1,-1):
        if tail_junk(lines[i]): cut=i
        else: break
    body="\n".join(lines[:cut]); body=TAG.sub("",body)
    return body
rows=con.execute("SELECT id,resource_id,qtype,answer,analysis FROM questions WHERE pickable=1").fetchall()
tag=[r for r in rows if TAG.search(r["answer"] or "") or (PAPER.search(r["answer"] or "") and PAGE.search(r["answer"] or ""))]
good=[]; shell=[]; frag=[]
for r in tag:
    b=strip_tail(r["answer"]); t=IMGLINE.sub("",b); t=re.sub(r"\s","",t)
    na=qa._nz(b)
    if len(t)<2 or qa._ANSWER_SHELL_LBL.sub("",na).strip()=="": shell.append((r,b))
    elif qa._ANSWER_TAIL_FRAG.search(na) and not re.search(u"[0-9)）。°%]$",na): frag.append((r,b))
    else: good.append((r,b))
print("可修:",len(good)," 空壳:",len(shell)," 残片:",len(frag)," 命中:",len(tag))
random.seed(83)
print("\n可修扩样30:")
for r,b in random.sample(good,30):
    print("  #%d [%s] 净:[%s]"%(r["id"],r["qtype"],b.replace("\n","/")[:34]))
con.close()
