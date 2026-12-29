# -*- coding: utf-8 -*-
import sqlite3, os, sys, json, collections, csv
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT); os.chdir(ROOT)
import app
DB=os.path.join(ROOT,"data","app.db")
OUT=os.path.join(ROOT,"data","export","_r98_D482分界分布_20261216.csv")
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row; cur=con.cursor()
rows=cur.execute("SELECT resource_id,images FROM questions WHERE images<>'[]' AND images IS NOT NULL LIMIT 5000").fetchall()
buck=collections.Counter(); w_buck=collections.Counter(); rows_out=[]
hit=0; tot=0
for r in rows:
    try: names=json.loads(r["images"] or "[]")
    except Exception: continue
    for fn in names:
        tot+=1
        pw,ph=app._img_px(r["resource_id"],fn)
        if not pw or not ph: continue
        hw=pw/float(ph)
        old = len(names)<=3 and pw>=70 and ph>=30 and hw>=1.8
        if not old: continue
        hit+=1
        wmf=app._wmf_size(r["resource_id"],fn)
        if wmf:
            h=wmf[1]; grp="wmf"
            if h<30: b="<30"; buck["wmf<30"]+=1
            elif h<40: b="30-39"; buck["wmf30-39"]+=1
            elif h<50: b="40-49"; buck["wmf40-49"]+=1
            else: b=">=50"; buck["wmf>=50"]+=1
        else:
            grp="nowmf"; b="无wmf位图"; buck["nowmf"]+=1
        if pw<70: w_buck["pw<70"]+=1
        elif pw<120: w_buck["pw70-119"]+=1
        else: w_buck["pw>=120"]+=1
        rows_out.append({"rid":r["resource_id"],"fn":fn,"grp":grp,"pw":pw,"ph":ph,
                          "hw":round(hw,2),"wmf_h":(wmf[1] if wmf else ""),"bucket":b})
print("抽样图数",tot,"命中旧放大档",hit)
print("wmf 外框高分桶:",dict((k,v) for k,v in buck.items() if k.startswith("wmf")))
print("无wmf:",buck["nowmf"])
print("位图宽分布:",dict(w_buck))
with open(OUT,"w",encoding="utf-8-sig",newline="") as f:
    w=csv.DictWriter(f,fieldnames=["rid","fn","grp","pw","ph","hw","wmf_h","bucket"]); w.writeheader(); w.writerows(rows_out)
print("saved",OUT)
con.close()
