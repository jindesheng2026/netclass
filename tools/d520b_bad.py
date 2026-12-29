# -*- coding: utf-8 -*-
# D520-B 选项抽空+表格堆题干 复合坏题
import sqlite3, os, sys, re, json, random, collections
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("SELECT id,resource_id,seq,qtype,stem,options,answer,analysis FROM questions WHERE pickable=1 AND qtype='choice'").fetchall()
def opts(op):
    try:
        o=json.loads(op); return o if isinstance(o,list) else []
    except Exception: return []
def core(o):
    s=re.sub(r'[|\s【IMG:[^】]*】]','',str(o))
    return s
bad=[]; norm=[]
for r in rows:
    o=opts(r["options"])
    if not o: continue
    stem=r["stem"] or ""
    oc=[core(x) for x in o]
    # 选项抽空：每项核心只剩 <=2 字（标号 A/B/C/D）
    if all(len(x)<=2 for x in oc) and len(oc)>=2 and stem.count("|")>=2:
        bad.append((r,oc))
    elif stem.count("|")>=2:
        norm.append(r)
print("选项抽空+表格堆题干:",len(bad))
print("题干含竖线但选项正常:",len(norm))
ans=collections.Counter("有答案" if qa._nz(r["answer"]) else "空答案" for r,oc in bad)
print("答案:",dict(ans))
random.seed(17)
for r,oc in random.sample(bad,min(20,len(bad))):
    print("\n#%d 答:[%s] 选核心:%s"%(r["id"],qa._nz(r["answer"])[:8],oc))
    print("  干:",(r["stem"] or "").replace("\n"," ⏎ ")[:120])
con.close()
