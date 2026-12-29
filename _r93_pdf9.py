# -*- coding: utf-8 -*-
import sqlite3, sys, fitz, re
sys.path.insert(0, r"E:\jin\netclass")
c=sqlite3.connect(r"E:\jin\netclass\data\app.db"); c.row_factory=sqlite3.Row
for rid,kw in [(743297,["无解","方程"]),(731821,["非负","0","="]),(732546,["无解","写出"])]:
    r=c.execute("select path,name from resources where id=?",(rid,)).fetchone()
    doc=fitz.open(r["path"]); print("#"*20,rid,r["name"],"pages=",len(doc))
    for i in range(len(doc)):
        t=doc[i].get_text().replace("\n"," ")
        hit=[k for k in kw if k in t]
        if hit:
            print("p%d %s: %s"%(i+1,hit,t[:120]))
    doc.close()
