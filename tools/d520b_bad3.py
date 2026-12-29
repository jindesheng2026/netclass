# -*- coding: utf-8 -*-
# D520-B dry：选项抽空为标号（文本表格堆题干 / 图堆题干）全库量化
import sqlite3, os, sys, re, json, random, collections
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("SELECT id,resource_id,seq,qtype,stem,options,answer,analysis FROM questions WHERE pickable=1 AND qtype IN ('choice','multi')").fetchall()
def opts(op):
    try:
        o=json.loads(op); return o if isinstance(o,list) else []
    except Exception: return []
IMG=qa.IMG_RE
TBL=re.compile(r'(\|\s*[^|]+\s*){3,}\|')
def core(o):
    return re.sub(r'[|\s．.、:：]','',IMG.sub('',str(o)))
bad=[]
for r in rows:
    o=opts(r["options"])
    if not (2<=len(o)<=6): continue
    oc=[core(x) for x in o]
    if not all(re.fullmatch(r'[A-D]',x) for x in oc if x): continue
    if not any(x in ('A','B','C','D') for x in oc): continue
    stem=r["stem"] or ""
    img_n=len(IMG.findall(stem))
    if TBL.search(stem) or img_n>=len(o):
        why="表格" if TBL.search(stem) else "图堆"
        bad.append((r,oc,why,img_n))
print("命中:",len(bad))
print("分支:",dict(collections.Counter(w for _,_,w,_ in bad)))
print("答案:",dict(collections.Counter("有答案" if qa._nz(r["answer"]) else "空答案" for r,_,_,_ in bad)))
random.seed(23)
for r,oc,why,img_n in random.sample(bad,min(30,len(bad))):
    print("\n#%d [%s] 答:[%s] %s 图%d 选:%s"%(r["id"],r["qtype"],qa._nz(r["answer"])[:8],why,img_n,oc))
    print("  干:",(r["stem"] or "").replace("\n"," ⏎ ")[:100])
con.close()
