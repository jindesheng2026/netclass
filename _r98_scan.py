# -*- coding: utf-8 -*-
import sqlite3, os, sys, json, struct, collections
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT); os.chdir(ROOT)
import app, config
DB=os.path.join(ROOT,"data","app.db")
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row; cur=con.cursor()
n_q=cur.execute("SELECT COUNT(*) FROM questions WHERE images<>'[]' AND images IS NOT NULL").fetchone()[0]
print("挂图题数",n_q)
# 抽样：取前 5000 题统计图尺寸分布
rows=cur.execute("SELECT resource_id,images FROM questions WHERE images<>'[]' AND images IS NOT NULL LIMIT 5000").fetchall()
stat=collections.Counter(); hit=0; tot=0
wmf_h=[]; nowmf_h=[]
for r in rows:
    try: names=json.loads(r["images"] or "[]")
    except Exception: continue
    for fn in names:
        tot+=1
        pw,ph=app._img_px(r["resource_id"],fn)
        wmf=app._wmf_size(r["resource_id"],fn)
        if not pw or not ph: continue
        hw=pw/float(ph)
        cond = len(names)<=3 and pw>=70 and ph>=30 and hw>=1.8
        if cond: hit+=1
        if wmf:
            stat["wmf"]+=1; wmf_h.append(wmf[1])
        else:
            stat["nowmf"]+=1; nowmf_h.append(ph)
print("抽样图数",tot,"命中放大档",hit)
print("wmf",stat["wmf"],"无wmf",stat["nowmf"])
import statistics as st
if wmf_h:
    wmf_h.sort()
    print("wmf外框高 中位/最大/分位:",st.median(wmf_h),max(wmf_h),
          [wmf_h[int(len(wmf_h)*q)] for q in (0.5,0.75,0.9,0.95)])
if nowmf_h:
    nowmf_h.sort()
    print("无wmf位图高 中位/最大:",st.median(nowmf_h),max(nowmf_h))
con.close()
