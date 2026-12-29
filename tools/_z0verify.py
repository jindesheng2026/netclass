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
print("=== 目标卷（应无宽0框）===")
for rid in ["13144","13219","13233","13251","13105","51553","17648"]:
    path = c.execute("select path,ext from resources where id=?", (rid,)).fetchone()
    doc = pymupdf.open(path[0])
    with pdfplumber.open(path[0]) as pdf:
        bad = 0; tot = 0
        for pno in range(min(3, len(pdf.pages))):
            pg = doc[pno]; pl = pdf.pages[pno]
            new = textkit._page_figure_rects(pg, pl.width, pl.height)
            old = old_rects(pg, pl.width, pl.height)
            z = sum(1 for b in new if b[2]-b[0] < 2 or b[3]-b[1] < 2)
            bad += z; tot += len(new)
            if pno == 0:
                print("  %-6s 页1 旧%2d框 新%2d框 宽0数%d 可见区%.0fx%.0f" % (rid, len(old), len(new), z, pg.rect.width, pg.rect.height))
    doc.close()
    print("  %-6s 前3页 新框合计%d 宽0=%d" % (rid, tot, bad))
