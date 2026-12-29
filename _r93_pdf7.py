# -*- coding: utf-8 -*-
import sqlite3, os, sys, fitz
sys.path.insert(0, r"E:\jin\netclass")
c=sqlite3.connect(r"E:\jin\netclass\data\app.db"); c.row_factory=sqlite3.Row
for rid,pages,tag in [(731045,range(1,8),"731045"),(732546,range(1,10),"732546")]:
    r=c.execute("select path from resources where id=?",(rid,)).fetchone()
    doc=fitz.open(r["path"])
    print("#"*30,tag)
    for i in pages:
        if i-1>=len(doc): break
        t=doc[i-1].get_text().replace("\n"," ")
        print("p%d: %s"%(i,t[:150]))
    doc.close()
