# -*- coding: utf-8 -*-
import sqlite3, os, re, json, csv, random
ROOT=r"E:\jin\netclass"
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
KPOINT=re.compile(r"^\s*考点\s*[:：]")
SCORE=re.compile(r"评分说明|评分标准|【评分")
rows=con.execute("SELECT id,resource_id,qtype,cond_reason,stem,options,answer,analysis FROM questions WHERE pickable=1 AND coalesce(trim(cond_reason),'')<>''").fetchall()
kp=[]; sc=[]
for r in rows:
    st=r["stem"] or ""
    try: opts=json.loads(r["options"] or "[]")
    except: opts=[]
    has_opt=isinstance(opts,list) and len(opts)>=2
    ae=not (r["answer"] or "").strip(); xae=not (r["analysis"] or "").strip()
    if KPOINT.match(st) and not has_opt and ae and xae: kp.append(r)
    if SCORE.search(st) and not has_opt and ae and xae: sc.append(r)
print("考点段:",len(kp)," 评分说明段:",len(sc))
for r in kp[:15]: print("  K #%d rid%d | %s"%(r["id"],r["resource_id"],(r["stem"] or "").replace("\n"," ")[:38]))
for r in sc: print("  S #%d rid%d | %s"%(r["id"],r["resource_id"],(r["stem"] or "").replace("\n"," ")[:38]))
# rid 分布
import collections
print("考点 rid:",collections.Counter(r["resource_id"] for r in kp).most_common(6))
con.close()
