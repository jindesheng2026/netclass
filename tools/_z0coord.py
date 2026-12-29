# -*- coding: utf-8 -*-
import sys, os, sqlite3
sys.path.insert(0, r"E:\jin\netclass")
import pymupdf, pdfplumber
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
for rid, pno in [("13251",3),("13144",1),("13233",1),("13219",1),("13105",2)]:
    path = c.execute("select path from resources where id=?", (rid,)).fetchone()[0]
    doc = pymupdf.open(path); pg = doc[pno-1]
    with pdfplumber.open(path) as pdf:
        pl = pdf.pages[pno-1]
        print("%-6s 页%d | pdfplumber %.1fx%.1f rot=%s | pymupdf rect %.1fx%.1f rot=%d mediabox=%s cropbox=%s" % (
            rid, pno, pl.width, pl.height, pl.rotation, pg.rect.width, pg.rect.height, pg.rotation,
            tuple(round(v,1) for v in pg.mediabox), tuple(round(v,1) for v in pg.cropbox)))
    doc.close()
