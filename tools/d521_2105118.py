# -*- coding: utf-8 -*-
import sqlite3, os, sys, json
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
for i in [2105118]:
    r=con.execute("SELECT id,resource_id,stem,qtype,answer,analysis,options FROM questions WHERE id=?",(i,)).fetchone()
    print("#%d rid=%s [%s] 答:%s"%(r["id"],r["resource_id"],r["qtype"],r["answer"]))
    print("stem:",(r["stem"] or "")[:120])
    print("ana :",(r["analysis"] or "")[:120])
    try: v=json.loads(r["options"] or "[]")
    except Exception: v=[]
    for k,o in enumerate(v): print("  %s. %s"%(chr(65+k),o))
con.close()
