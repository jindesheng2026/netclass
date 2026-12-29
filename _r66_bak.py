# -*- coding: utf-8 -*-
import sqlite3, os, sys, time, json
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900); c.execute("PRAGMA busy_timeout=900000")
c.execute("""CREATE TABLE IF NOT EXISTS _r66_bak(
  id INTEGER, field TEXT, old TEXT, new TEXT, ts TEXT)""")
qid=1786097
r=c.execute("SELECT stem,options,answer,analysis,images,qtype FROM questions WHERE id=?",(qid,)).fetchone()
fields=["stem","options","answer","analysis","images","qtype"]
ts=time.strftime("%Y-%m-%d %H:%M:%S")
for f,v in zip(fields,r):
    c.execute("INSERT INTO _r66_bak(id,field,old,new,ts) VALUES(?,?,?,?,?)",(qid,f,v,None,ts))
c.commit()
print("备份完成：")
for f,v in zip(fields,r):
    print(f"  {f}: {v!r}")
c.close()
