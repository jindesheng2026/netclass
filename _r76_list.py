# -*- coding: utf-8 -*-
import sqlite3, os, sys, json
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900000); c.row_factory=sqlite3.Row
for r in c.execute("""SELECT id,seq,qtype,substr(stem,1,48) stem,images,answer FROM questions
  WHERE resource_id=512881 ORDER BY seq,id"""):
    imgs=json.loads(r['images'] or '[]')
    print(f"seq{r['seq']:>3} #{r['id']} {r['qtype']:<6} ans={r['answer']} imgs={imgs}")
    print("     ",(r['stem'] or '').replace("\n"," ")[:50])
c.close()
