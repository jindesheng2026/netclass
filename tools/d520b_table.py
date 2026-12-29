# -*- coding: utf-8 -*-
# D520-B 表格平铺族扫描：题干/选项竖线碎片 + 多列对齐
import sqlite3, os, sys, re, json, random, collections
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("SELECT id,resource_id,seq,qtype,stem,options,answer,analysis FROM questions WHERE pickable=1").fetchall()
bar=[]; colalign=[]
for r in rows:
    stem=r["stem"] or ""; op=r["options"] or ""
    nb=stem.count("|")+op.count("|")
    if nb>=2: bar.append((r,nb))
print("题干/选项含 |≥2:",len(bar))
# 形态细分：纯竖线数据表 vs 正常选项分隔
stat=collections.Counter()
for r,nb in bar:
    stat[r["qtype"]]+=1
print("题型:",dict(stat))
random.seed(13)
for r,nb in random.sample(bar,min(20,len(bar))):
    print("\n#%d [%s] |×%d 答:[%s]"%(r["id"],r["qtype"],nb,qa._nz(r["answer"])[:10]))
    print("  干:",(r["stem"] or "").replace("\n"," ⏎ ")[:110])
    if r["options"]: print("  选:",(r["options"] or "")[:80])
con.close()
