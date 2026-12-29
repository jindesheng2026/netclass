# -*- coding: utf-8 -*-
import sqlite3, os, sys, json, collections, statistics as st
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT); os.chdir(ROOT)
import app
DB=os.path.join(ROOT,"data","app.db")
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row; cur=con.cursor()
rows=cur.execute("SELECT resource_id,images FROM questions WHERE images<>'[]' AND images IS NOT NULL LIMIT 8000").fetchall()
hit=[]
for r in rows:
    try: names=json.loads(r["images"] or "[]")
    except Exception: continue
    for fn in names:
        pw,ph=app._img_px(r["resource_id"],fn)
        if not pw or not ph: continue
        hw=pw/float(ph)
        if len(names)<=3 and pw>=70 and ph>=30 and hw>=1.8:
            wmf=app._wmf_size(r["resource_id"],fn)
            hit.append((r["resource_id"],fn,pw,ph,hw,wmf))
print("命中放大档图数",len(hit))
wmf=[x for x in hit if x[5]]; now=[x for x in hit if not x[5]]
print("  其中 wmf",len(wmf)," 无wmf",len(now))
# wmf 外框高分布
wh=sorted(x[5][1] for x in wmf)
if wh:
    print("wmf外框高 中位/p50/p75/p90/p95/max:",st.median(wh),wh[len(wh)//2],
          wh[int(len(wh)*.75)],wh[int(len(wh)*.9)],wh[int(len(wh)*.95)],max(wh))
    bins=collections.Counter()
    for h in wh:
        bins["<30" if h<30 else "30-39" if h<40 else "40-49" if h<50 else "50-69" if h<70 else ">=70"]+=1
    print("wmf外框高分布:",dict(bins))
# 无wmf位图高
nh=sorted(x[3] for x in now)
if nh:
    bins=collections.Counter()
    for h in nh:
        bins["30-49" if h<50 else "50-69" if h<70 else "70-99" if h<100 else "100-199" if h<200 else ">=200"]+=1
    print("无wmf位图高分布:",dict(bins))
con.close()
