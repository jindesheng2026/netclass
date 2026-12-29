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
ids = [r[0] for r in c.execute("select id from resources where ext='.pdf' and pickable!=0" if False else
        "select id from resources where ext='.pdf' and question_count>0 order by id desc limit 400")]
random.seed(7); random.shuffle(ids)
same = less = more = err = 0; det = []
for rid in ids[:25]:
    row = c.execute("select path from resources where id=?", (rid,)).fetchone()
    if not row or not os.path.exists(row[0]): continue
    try:
        doc = pymupdf.open(row[0])
        if len(doc) == 0: doc.close(); continue
        with pdfplumber.open(row[0]) as pdf:
            pg = doc[0]; pl = pdf.pages[0]
            o = old_rects(pg, pl.width, pl.height); n = textkit._page_figure_rects(pg, pl.width, pl.height)
            mb = pg.mediabox; vis = pg.rect
            tag = "同" if len(o)==len(n) else ("新少" if len(n)<len(o) else "新多")
            if len(o)==len(n): same += 1
            elif len(n)<len(o): less += 1
            else: more += 1
            if len(o)!=len(n):
                det.append((rid, len(o), len(n), round(vis.width,1), round(mb.width,1), round(vis.height,1), round(mb.height,1)))
        doc.close()
    except Exception as e:
        err += 1
print("抽样25卷 第1页：框数相同 %d / 新更少 %d / 新更多 %d / 异常 %d" % (same, less, more, err))
print("差异明细 (卷, 旧, 新, 可见宽, 版面宽, 可见高, 版面高):")
for d in det: print("  ", d)
