# -*- coding: utf-8 -*-
import sqlite3, sys, fitz
sys.path.insert(0, r"E:\jin\netclass")
c=sqlite3.connect(r"E:\jin\netclass\data\app.db"); c.row_factory=sqlite3.Row
r=c.execute("select path from resources where id=?",(731821,)).fetchone()
doc=fitz.open(r["path"])
for p in [22,23,26,27]:
    doc[p-1].get_pixmap(matrix=fitz.Matrix(2,2)).save(r"E:\jin\netclass\data\export\_r93_731821_p%d.png"%p)
    print("saved",p)
doc.close()
