# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, collections
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
TAG=re.compile(r"【\s*(?:知识点|难度|解析|答案|考点|方法|题型|详解|思路|点拨)\s*】")
PAPER=re.compile(r"第[一二三四五六七八九十0-9]+章|提升卷|解析版|汇编|易错题|专题|期中|期末|月考|模拟|中考|分层练习|真题|通关|百练|专项训练|类题型突破|十大题型|新考法|考点专练|必刷|七年级|八年级|九年级|七上|七下|八上|八下|九上|九下|数学·|压轴题|【北师】|【人教版】")
PAGE=re.compile(r"页\s*第?\s*[0-9一二三四五六七八九十]*")
rows=con.execute("SELECT id,resource_id,qtype,stem,options,answer,analysis FROM questions WHERE pickable=1").fetchall()
buck=collections.Counter(); short=[]
for r in rows:
    a=r["answer"] or ""
    if not (TAG.search(a) or (PAPER.search(a) and PAGE.search(a))): continue
    st=r["stem"] or ""; zh=len(re.findall(u"[一-龥]",st))
    if zh<4: buck["题干极短"]+=1; short.append((r["id"],r["qtype"],st[:30]))
    elif len(r["options"] or "")>=4: buck["选项齐全"]+=1
    elif len(st)<12: buck["题干短"]+=1
    else: buck["题干完整"]+=1
print(dict(buck))
for x in short[:15]: print("  ",x)
con.close()
