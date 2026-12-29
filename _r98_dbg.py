# -*- coding: utf-8 -*-
import sqlite3, os, sys, json, re
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT); os.chdir(ROOT)
import app, config
DB=os.path.join(ROOT,"data","app.db")
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row; cur=con.cursor()
for i in ["1706434","1706450"]:
    r=cur.execute("SELECT resource_id,stem FROM questions WHERE id=?",(i,)).fetchone()
    rid=r["resource_id"]; s=r["stem"]
    m=app.IMG_RE.search(s); fn=m.group(1); name=app._media_name(fn)
    pW,pH=app._img_px(rid,fn); wmf=app._wmf_size(rid,fn); sz=app._img_size(rid,fn)
    nimg=len(app.IMG_RE.findall(s)); hint=app._figure_hint(s)
    print(f"#{i} rid={rid} {fn}")
    print("  位图",pW,pH,"比",pW/pH if pH else 0,"wmf",wmf,"size",sz,"nimg",nimg,"hint",hint)
    print("  wmf_is_formula=",app._wmf_is_formula(rid,name))
    print("  big_formula=",pW>=1500 and pH>=400 and pH/float(pW)<=0.70 and nimg<=3 and not hint)
    print("  D258:",pW>=1400 and 450<=pH<=750 and pW/float(pH)>=2.5)
    print("  684档:",pW>=2000 and pH>=250 and pH/float(pW)<=0.30)
    print("  wmf档620:",app._wmf_is_formula(rid,name) and pW<2000 and (nimg>=6 or (pW>=1500 and pH>=400 and pH/float(pW)<=0.70 and nimg<=3 and not hint) or nimg<=5))
con.close()
