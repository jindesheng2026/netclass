# -*- coding: utf-8 -*-
import sqlite3, os, sys, fitz, re
sys.path.insert(0, r"E:\jin\netclass")
c=sqlite3.connect(r"E:\jin\netclass\data\app.db"); c.row_factory=sqlite3.Row
r=c.execute("select path from resources where id=731821").fetchone()
doc=fitz.open(r["path"])
for i,page in enumerate(doc):
    t=page.get_text().replace("\n"," ")
    if re.search(r"a\s*\+\s*3|b\s*−\s*2|b\s*-\s*2|非负|互为相反数|互为倒数",t):
        print("p%d"%(i+1),t[:200])
doc.close()
