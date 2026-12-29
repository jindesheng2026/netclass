# -*- coding: utf-8 -*-
import sys, os, sqlite3, random
sys.path.insert(0, r"E:\jin\netclass")
import pymupdf, pdfplumber, textkit

def old_rects(page, page_w, page_h):
    rects = []
    try:
        for info in page.get_image_info():
            b = info.get('bbox')
            if b: rects.append(list(b))
    except Exception: pass
    try:
        for d in page.get_drawings():
            r = d.get('rect')
            if r: rects.append([r.x0, r.y0, r.x1, r.y1])
    except Exception: pass
    keep = []
    for x0, y0, x1, y1 in rects:
        w, h = x1-x0, y1-y0
        if w < 18 or h < 14: continue
        if y1 < 26 or y0 > page_h-24: continue
        if h < 9 and w > page_w*0.55: continue
        if w*h < 700: continue
        keep.append([x0,y0,x1,y1])
    boxes = textkit._cluster_rects(keep)
    clean = []
    for x0,y0,x1,y1 in boxes:
        w,h = x1-x0, y1-y0
        if h < 12 and w > page_w*0.5: continue
        if w > page_w*0.92 and h > page_h*0.92: continue
        clean.append([x0,y0,x1,y1])
    return clean

c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
path = c.execute("select path from resources where id='17648'").fetchone()[0]
doc = pymupdf.open(path)
with pdfplumber.open(path) as pdf:
    pg = doc[0]; pl = pdf.pages[0]
    print("可见区", tuple(round(v,1) for v in pg.rect))
    old = old_rects(pg, pl.width, pl.height); new = textkit._page_figure_rects(pg, pl.width, pl.height)
    print("旧框:")
    for r in old: print("   (%.1f,%.1f,%.1f,%.1f) %.1fx%.1f" % (r[0],r[1],r[2],r[3],r[2]-r[0],r[3]-r[1]))
    print("新框:")
    for r in new: print("   (%.1f,%.1f,%.1f,%.1f) %.1fx%.1f" % (r[0],r[1],r[2],r[3],r[2]-r[0],r[3]-r[1]))
doc.close()
