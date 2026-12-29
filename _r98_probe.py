# -*- coding: utf-8 -*-
import sqlite3, os, sys
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT); os.chdir(ROOT)
import app
DB=os.path.join(ROOT,"data","app.db")
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row; cur=con.cursor()
for i in ["1696682","1288704"]:
    r=cur.execute("SELECT id,resource_id,stem,images,answer FROM questions WHERE id=?",(i,)).fetchone()
    if not r: print(i,"未找到"); continue
    print("="*80)
    print(f"#{r['id']} rid={r['resource_id']}")
    print("stem:",(r["stem"] or "")[:80])
    print("images:",r["images"])
    try:
        names=__import__("json").loads(r["images"] or "[]")
    except Exception: names=[]
    for fn in names:
        pw,ph=app._img_px(r["resource_id"],fn)
        wmf=app._wmf_size(r["resource_id"],fn)
        print(f"  {fn} 位图={pw}x{ph} 比={pw/ph if ph else 0:.2f} wmf={wmf}")
con.close()
