# -*- coding: utf-8 -*-
import sys, os, sqlite3
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
for rid in (13761,20315):
    print("=== rid",rid)
    for r in con.execute("SELECT id,stem,options,images,answer FROM questions WHERE resource_id=? AND pickable=1 LIMIT 3",(rid,)):
        print("  #%d options=[%s] images=[%s]"%(r['id'],(r['options'] or '')[:40],(r['images'] or '')[:40]))
con.close()
