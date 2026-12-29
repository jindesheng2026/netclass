# -*- coding: utf-8 -*-
import sqlite3, os, sys, json
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT); os.chdir(ROOT)
import app
DB=os.path.join(ROOT,"data","app.db")
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row; cur=con.cursor()
for i in ["1696740","1706434","1706450","1295224","1228204"]:
    r=cur.execute("SELECT id,resource_id,images,stem FROM questions WHERE id=?",(i,)).fetchone()
    if not r: print(i,"未找到"); continue
    print("="*70); print(f"#{r['id']} rid={r['resource_id']}")
    print("stem:",(r["stem"] or "")[:60])
    try: names=json.loads(r["images"] or "[]")
    except Exception: names=[]
    for fn in names:
        pw,ph=app._img_px(r["resource_id"],fn); wmf=app._wmf_size(r["resource_id"],fn)
        hw=pw/ph if ph else 0
        print(f"  {fn} 位图={pw}x{ph} 比={hw:.2f} wmf={wmf}")
con.close()
