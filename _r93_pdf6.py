# -*- coding: utf-8 -*-
import sqlite3, os, sys, fitz
sys.path.insert(0, r"E:\jin\netclass")
c=sqlite3.connect(r"E:\jin\netclass\data\app.db"); c.row_factory=sqlite3.Row
def render(rid,pages,tag):
    r=c.execute("select path from resources where id=?",(rid,)).fetchone()
    doc=fitz.open(r["path"])
    for p in pages:
        doc[p-1].get_pixmap(matrix=fitz.Matrix(2,2)).save(r"E:\jin\netclass\data\export\_r93_%s_p%d.png"%(tag,p))
        print("saved",tag,p)
    doc.close()
render(736666,[29],"736666")
render(732803,[20],"732803")
