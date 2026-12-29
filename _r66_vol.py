# -*- coding: utf-8 -*-
import sqlite3, os, sys
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900)
rows=c.execute("""SELECT id,seq,qtype,stem,answer,analysis,images FROM questions
 WHERE resource_id=738083 ORDER BY seq""").fetchall()
for qid,seq,qt,stem,ans,ana,img in rows:
    st=(stem or "").replace("\n"," ")[:55]
    an=(ana or "").replace("\n"," ")[:45]
    print(f"#{qid} seq={seq} {qt} ans={ans}")
    print("  stem:",st)
    print("  ana :",an)
    print("  img :",img)
c.close()
