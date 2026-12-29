# -*- coding: utf-8 -*-
# D520-B 收紧：表格行(一行>=3列) + 选项抽空为 A-D 标号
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
IMG=qa.IMG_RE
# 表格行：| 单元格 | 单元格 | 单元格 | （>=3 列，>=2 个分隔竖线）
TBL=re.compile(r'(\|\s*[^|]+\s*){3,}\|')
def core(o):
    return re.sub(r'[|\s]','',IMG.sub('',str(o)))
bad=[]
for r in rows:
    o=opts(r["options"])
    if not o: continue
    stem=r["stem"] or ""
    oc=[core(x) for x in o]
    is_label=all(re.fullmatch(r'[A-D]',x) for x in oc if x) and any(x in ('A','B','C','D') for x in oc)
    if is_label and TBL.search(stem):
        bad.append((r,oc))
print("抽空标号+表格行:",len(bad))
print("答案:",dict(collections.Counter("有答案" if qa._nz(r["answer"]) else "空答案" for r,_ in bad)))
random.seed(19)
for r,oc in random.sample(bad,min(22,len(bad))):
    print("\n#%d 答:[%s] 选:%s"%(r["id"],qa._nz(r["answer"])[:8],oc))
    print("  干:",(r["stem"] or "").replace("\n"," ⏎ ")[:120])
con.close()
