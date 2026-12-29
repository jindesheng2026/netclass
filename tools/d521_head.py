# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, collections
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa, img_guard
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
smap=qa._subject_map(con)
rows=con.execute("SELECT id,resource_id,stem,qtype,answer,analysis,options FROM questions WHERE pickable=1").fetchall()
heads=[]
for r in rows:
    d=dict(r); d["_subject"]=smap.get(d["resource_id"],"")
    try: res=qa.check_q(d)
    except Exception: continue
    if any(f=="img_head" for f,_,_ in res): heads.append(r)
print("img_head 命中",len(heads))
closed=0; lost=0; closed_ids=[]; lost_ids=[]
for r in heads:
    mdir=os.path.join(ROOT,"data","media",str(r["resource_id"]))
    any_close=False; any_lost=False
    for f in ("stem","options","answer","analysis"):
        v=r[f]
        if not v or u"【IMG:" not in v: continue
        nv,k=img_guard.close_heads(v,mdir)
        if k: any_close=True
        # 找不回：仍含断头（【IMG: 后无 】）
        if re.search(u"【IMG:[^】]*$",nv or "") or re.search(u"【IMG:[^】]*\\.(?!png|jpg|jpeg|wmf|gif|bmp|emf|tiff)[^】]*",nv or ""):
            any_lost=True
    if any_close: closed+=1; closed_ids.append(r["id"])
    if any_lost: lost+=1; lost_ids.append((r["id"],r["resource_id"],(r["stem"] or "")[:40]))
print("可闭合",closed," 真丢失/未闭合",lost)
for x in lost_ids[:12]: print("  丢失 #%d rid=%s %s"%(x[0],x[1],x[2]))
con.close()
