# -*- coding: utf-8 -*-
import sqlite3, os, sys, json
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT); os.chdir(ROOT)
import app
DB=os.path.join(ROOT,"data","app.db")
IDS=["1696740","1706434","1706450","1295224","1696682","1288704"]
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row; cur=con.cursor()
for i in IDS:
    r=cur.execute("SELECT resource_id,images,stem FROM questions WHERE id=?",(i,)).fetchone()
    if not r: print(f"#{i} 缺题"); continue
    try: names=json.loads(r["images"] or "[]")
    except Exception: names=[]
    print(f"#{i} rid={r['resource_id']} 图数={len(names)}")
    for fn in names[:4]:
        pw,ph=app._img_px(r["resource_id"],fn)
        wm=app._wmf_size(r["resource_id"],fn)
        ok = (wm is None or wm[1]>=30)
        hw = (pw/ph) if ph else 0
        old = (pw and ph and pw>=70 and ph>=30 and hw>=1.8)
        print(f"   {fn} 位图={pw}x{ph} 比={hw:.2f} wmf外框={wm} _ok={ok} 旧判据命中={old}")
con.close()
