# -*- coding: utf-8 -*-
import sqlite3, os, sys, json
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
IDS=[589146,607733,2105118,2123933,2123934,2126443,2123937,2171544]
for i in IDS:
    r=con.execute("SELECT id,options,answer FROM questions WHERE id=?",(i,)).fetchone()
    try: v=json.loads(r["options"] or "[]")
    except Exception: v=[]
    print("#%d 答:%s"%(r["id"],r["answer"]))
    for k,o in enumerate(v): print("   %s. %s"%(chr(65+k),o))
con.close()
