# -*- coding: utf-8 -*-
import sqlite3, os, re, sys
ROOT=r"E:\jin\netclass"; MED=os.path.join(ROOT,"data","media")
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("""SELECT q.id,q.resource_id,q.qtype,q.stem,q.answer,q.analysis FROM quality_flags f
JOIN questions q ON q.id=f.qid WHERE f.flag='stem_answer_shell' AND f.active=1 AND q.pickable=1""").fetchall()
ASK=re.compile(u"已知|如图|求|请|问|如图所示|下列|下面|计算|化简|解方程|填空|选择|判断|证明|探究|观察|看图")
cands=[]
for r in rows:
    s=r["stem"] or ""
    refs=len(re.findall(r"【IMG:",s+(r["answer"] or "")+(r["analysis"] or "")))
    mdir=os.path.join(MED,str(r["resource_id"]))
    files=os.listdir(mdir) if os.path.isdir(mdir) else []
    has_ask=bool(ASK.search(s))
    cands.append((r,refs,len(files),has_ask))
# 分档：无提问词、refs=0、rid目录空 → 图文双丢候选
drop=[x for x in cands if not x[3] and x[1]==0 and x[2]==0]
keep=[x for x in cands if x not in drop]
print("总",len(cands)," 图文双丢候选",len(drop)," 留档",len(keep))
print("\n--- 双丢候选抽样 ---")
for r,refs,nf,ask in drop[:20]:
    print("  #%d rid=%s 目录%d S=%s"%(r["id"],r["resource_id"],nf,(r["stem"] or "")[:38].replace("\n"," ")))
print("\n--- 留档构成 ---")
from collections import Counter
print(Counter(("有图" if x[1]>0 else ("rid有目录" if x[2]>0 else "无图")) for x in keep))
con.close()
