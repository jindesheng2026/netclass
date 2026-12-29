# -*- coding: utf-8 -*-
import sqlite3, os, sys, fitz, re
sys.path.insert(0, r"E:\jin\netclass")
c=sqlite3.connect(r"E:\jin\netclass\data\app.db"); c.row_factory=sqlite3.Row
r=c.execute("select path from resources where id=731821").fetchone()
doc=fitz.open(r["path"])
for i,page in enumerate(doc):
    t=page.get_text().replace("\n"," ")
    for kw in ["转化为乘法","乘法运算正确","a+3","a − 3","绝对值","平方","0"]:
        if kw in t:
            print("p%d [%s] %s"%(i+1,kw,t[:160])); break
doc.close()
