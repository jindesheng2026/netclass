# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, random, collections, json
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("SELECT id,resource_id,seq,qtype,stem,options,answer,analysis FROM questions WHERE pickable=1").fetchall()
TBL=qa._TBL_ROW if hasattr(qa,"_TBL_ROW") else re.compile(r'(\|\s*[^|]+\s*){3,}\|')
hit=[]
for r in rows:
    if TBL.search(r["stem"] or ""): hit.append(r)
print("题干表格平铺:",len(hit),dict(collections.Counter(r["qtype"] for r in hit)))
print("答案空:",sum(1 for r in hit if not qa._nz(qa.IMG_RE.sub("",r["answer"] or ""))))
# 选项状态
def opts(o):
    try: v=json.loads(o or "[]"); return v if isinstance(v,list) else []
    except Exception: return []
optfull=sum(1 for r in hit if len(opts(r["options"]))>=2)
print("options>=2:",optfull," options空:",len(hit)-optfull)
random.seed(173)
for r in random.sample(hit,min(24,len(hit))):
    print("\n#%d [%s] 答:[%s] opt=%d"%(r["id"],r["qtype"],qa._nz(r["answer"])[:12],len(opts(r["options"]))))
    print("  ",(r["stem"] or "").replace("\n"," | ")[:80])
con.close()
