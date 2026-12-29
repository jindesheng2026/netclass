# -*- coding: utf-8 -*-
import sqlite3, os, sys, fitz
sys.path.insert(0, r"E:\jin\netclass")
c=sqlite3.connect(r"E:\jin\netclass\data\app.db"); c.row_factory=sqlite3.Row
r=c.execute("select path from resources where id=731821").fetchone()
doc=fitz.open(r["path"])
for i in (17,23,24):
    pix=doc[i].get_pixmap(matrix=fitz.Matrix(2,2))
    pix.save(r"E:\jin\netclass\data\export\_r93_731821_p%d.png"%(i+1))
    print("saved",i+1)
doc.close()
