# -*- coding: utf-8 -*-
import sqlite3, os, sys, fitz
sys.path.insert(0, r"E:\jin\netclass")
c=sqlite3.connect(r"E:\jin\netclass\data\app.db"); c.row_factory=sqlite3.Row

def src(rid):
    r=c.execute("select path,name from resources where id=?",(rid,)).fetchone()
    return r["path"], r["name"]

def locate(rid, kws, tag):
    path,name=src(rid)
    print("="*72); print(tag,"rid",rid,name)
    if not path or not os.path.exists(path):
        print("  MISSING FILE",path); return
    doc=fitz.open(path)
    for i,page in enumerate(doc):
        t=page.get_text()
        if any(k in t for k in kws):
            pix=page.get_pixmap(matrix=fitz.Matrix(2,2))
            out=r"E:\jin\netclass\data\export\_r93_%s_p%d.png"%(tag,i+1)
            pix.save(out); print("  hit page",i+1,"->",out)
    doc.close()

locate(731821, ["转化为乘法","有理数的乘法","7","2.5"], "731821")
