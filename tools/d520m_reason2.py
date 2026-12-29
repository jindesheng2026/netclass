# -*- coding: utf-8 -*-
import sqlite3, os, collections, random
ROOT=r"E:\jin\netclass"
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("SELECT id,resource_id,qtype,cond_reason,stem,options,answer,analysis,has_answer FROM questions WHERE pickable=1 AND coalesce(trim(cond_reason),'')<>'' AND coalesce(cond_bad,0)=0").fetchall()
fl=collections.Counter(); nofl=0
for r in rows:
    fs=[x["flag"] for x in con.execute("SELECT flag FROM quality_flags WHERE qid=? AND active=1",(r["id"],))]
    if not fs: nofl+=1
    for f in fs: fl[f]+=1
print("无标",nofl,"既有标",dict(fl))
# 按 reason × 是否有选项/答案/解析
for reason in ("截断后仍是答案段","整段是教辅注记/评分标准","题干为答案段","配图文件缺失"):
    sub=[r for r in rows if r["cond_reason"].startswith(reason)]
    print("\n%s %d 条: 选项空%d 答案空%d 解析空%d"%(reason,len(sub),
        sum(1 for r in sub if not (r["options"] or "").strip() or r["options"]=="[]"),
        sum(1 for r in sub if not (r["answer"] or "").strip()),
        sum(1 for r in sub if not (r["analysis"] or "").strip())))
con.close()
