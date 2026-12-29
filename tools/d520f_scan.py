# -*- coding: utf-8 -*-
# D520-F 题型-答案形态错位
import sqlite3, os, sys, re, random, collections
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("SELECT id,resource_id,seq,qtype,stem,options,answer,analysis FROM questions WHERE pickable=1").fetchall()
IMG=qa.IMG_RE
LETTER=re.compile(r'^[A-E]$')
MULTI=re.compile(r'^[A-E]{2,6}$')
# 1) solve/fill 答案为单字母 A-E
solve_letter=[]
# 2) choice/multi 答案为整段文字（非字母串/非图）
choice_text=[]
for r in rows:
    qt=r["qtype"]; a=IMG.sub("",qa._nz(r["answer"] or "")).strip()
    if qt in ("solve","fill","judge"):
        if LETTER.match(a): solve_letter.append(r)
    elif qt in ("choice","multi"):
        if a and not LETTER.match(a) and not MULTI.match(a) and not a.startswith("【IMG"):
            choice_text.append(r)
print("solve/fill/judge 答案单字母:",len(solve_letter),dict(collections.Counter(r["qtype"] for r in solve_letter)))
print("choice/multi 答案整段文字:",len(choice_text),dict(collections.Counter(r["qtype"] for r in choice_text)))
random.seed(53)
print("\n--- solve/fill 单字母抽样 ---")
for r in random.sample(solve_letter,min(16,len(solve_letter))):
    print("#%d [%s] 答:[%s] %s"%(r["id"],r["qtype"],qa._nz(r["answer"]),(r["stem"] or "").replace("\n"," ")[:40]))
print("\n--- choice 整段文字抽样 ---")
for r in random.sample(choice_text,min(16,len(choice_text))):
    print("#%d [%s] 答:[%s] %s"%(r["id"],r["qtype"],qa._nz(r["answer"])[:16],(r["stem"] or "").replace("\n"," ")[:34]))
con.close()
