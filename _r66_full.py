# -*- coding: utf-8 -*-
import sqlite3, os, sys
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900)
rows=c.execute("""SELECT id,seq,qtype,stem,options,answer,analysis,images,has_answer,pickable,is_final,opts_bad
 FROM questions WHERE resource_id=738083 ORDER BY seq""").fetchall()
for r in rows:
    qid,seq,qt,stem,opts,ans,ana,img,ha,pk,fin,ob=r
    print(f"#{qid} seq={seq} {qt} ha={ha} pk={pk} fin={fin} ob={ob} ans={ans!r}")
    print("  stem:",(stem or "")[:80])
    print("  opts:",opts)
    print("  ana :",(ana or "")[:80])
    print("  img :",img)
c.close()
