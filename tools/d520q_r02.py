# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, random, collections
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT); sys.path.insert(0,os.path.join(ROOT,"tools"))
import issue_scan as IS
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("SELECT id,resource_id,qtype,stem,options,answer,analysis FROM questions WHERE pickable=1").fetchall()
R02_MARK=IS.R02_MARK
L=[]
for r in rows:
    try: ok=IS.py_r02_hold(r["stem"],r["answer"],r["analysis"])
    except Exception: ok=False
    if ok: L.append(r)
print("R02 命中",len(L))
buck=collections.Counter()
samples=collections.defaultdict(list)
for r in L:
    a=(r["answer"] or "").strip()
    lines=[l for l in a.split("\n") if l.strip()]
    mark=[l for l in lines if R02_MARK.search(l)]
    head_mark=bool(mark) and R02_MARK.search(lines[0])
    body=re.sub(u"[\\s．。；,、/：:（）()【】知识点考点难度详解解答分析点评专题标注]","",a)
    has_val=len(body)>=1
    if head_mark: k="标签开头"
    elif not has_val: k="标签壳无值"
    else: k="标签尾/夹中·有值"
    buck[k]+=1; samples[k].append((r["id"],r["qtype"],a,(r["stem"] or "")))
for k,n in buck.most_common(): print("  %-16s %d"%(k,n))
for k,L2 in samples.items():
    print("\n---",k,"---")
    random.seed(43)
    for x in random.sample(L2,min(6,len(L2))):
        print("  #%d [%s] 答:%s"%(x[0],x[1],x[2].replace("\n"," ⏎ ")[:60]))
con.close()
