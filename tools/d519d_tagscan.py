# -*- coding: utf-8 -*-
# D519-D 全库扫：答案混入【知识点】/【难度】/章节卷名/页码标签（主体答案正确、解析配套题干 → 可净化）
import sqlite3, os, sys, re, collections
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
TAG=re.compile(u"【\s*(?:知识点|难度|解析|答案|考点|方法|题型|详解)\s*】")
PAPER=re.compile(u"第[一二三四五六七八九十0-9]+章|提升卷|解析版|汇编|专题[练习]?|期中|期末|月考|模拟|中考")
PAGE=re.compile(u"页\s*第?\s*[0-9一二三四五六七八九十]*")
rows=con.execute("SELECT id,resource_id,qtype,stem,options,answer,analysis FROM questions WHERE pickable=1").fetchall()
hit=[]
for r in rows:
    a=r["answer"] or ""
    if TAG.search(a) or (PAPER.search(a) and PAGE.search(a)):
        hit.append(r)
print("答案混入标签/卷名/页码题:",len(hit))
# 分档：标签在尾部（主体在前）vs 答案整体是标签
tail=0; whole=0
for r in hit:
    a=r["answer"]
    # 去掉标签行后剩余主体
    body=TAG.sub("",a)
    body=re.sub(u"[\n\r\t 　]+","",body)
    if len(body)>=2: tail+=1
    else: whole+=1
print("主体在前(标签尾挂):",tail," 答案整体标签:",whole)
# 抽样
import random; random.seed(9)
for r in random.sample(hit,min(18,len(hit))):
    body=TAG.sub("",r["answer"] or "")
    print("\n#%d [%s] 析长=%d"%(r["id"],r["qtype"],len(r["analysis"] or "")))
    print("  答原文:",repr((r["answer"] or "")[:60]))
    print("  剥标签:",repr(body[:40]))
con.close()
