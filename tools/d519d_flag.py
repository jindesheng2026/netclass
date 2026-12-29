# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, collections
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
TAG=re.compile(r"【\s*(?:知识点|难度|解析|答案|考点|方法|题型|详解|思路|点拨)\s*】")
PAPER=re.compile(r"第[一二三四五六七八九十0-9]+章|提升卷|解析版|汇编|易错题|专题|期中|期末|月考|模拟|中考|分层练习|真题|通关|百练|专项训练|类题型突破|十大题型|新考法|考点专练|必刷|七年级|八年级|九年级|七上|七下|八上|八下|九上|九下|数学·|压轴题|【北师】|【人教版】")
PAGE=re.compile(r"页\s*第?\s*[0-9一二三四五六七八九十]*")
rows=con.execute("SELECT id,answer FROM questions WHERE pickable=1").fetchall()
tag=[r["id"] for r in rows if TAG.search(r["answer"] or "") or (PAPER.search(r["answer"] or "") and PAGE.search(r["answer"] or ""))]
fl=collections.Counter(); nofl=0
for qid in tag:
    fs=[x["flag"] for x in con.execute("SELECT flag FROM quality_flags WHERE qid=? AND active=1",(qid,))]
    if not fs: nofl+=1
    for f in fs: fl[f]+=1
print("命中",len(tag),"无标",nofl)
print("既有标:",dict(fl))
con.close()
