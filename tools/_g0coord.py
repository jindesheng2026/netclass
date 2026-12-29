# -*- coding: utf-8 -*-
import sys, os, sqlite3
sys.path.insert(0, r"E:\jin\netclass")
import pymupdf

TARGET = {17648:["g17648_p2_11.png","g17648_p3_13.png","g17648_p4_14.png","g17648_p4_15.png","g17648_p5_17.png","g17648_p5_18.png","g17648_p5_19.png"],
          17786:["g17786_p1_2.png","g17786_p3_19.png","g17786_p5_24.png"],
          51553:["g51553_p1_1.png"],
          51550:["g51550_p2_4.png"]}
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
for rid, files in TARGET.items():
    path = c.execute("select path from resources where id=?", (str(rid),)).fetchone()[0]
    doc = pymupdf.open(path)
    print("="*70); print("卷", rid, os.path.basename(path)[:50], "页数", len(doc))
    nimg = 0; hits = []
    for pno, page in enumerate(doc, 1):
        vis = page.rect
        for img in page.get_images(full=True):
            xref = img[0]
            for rect in page.get_image_rects(xref):
                if rect.width < 24 or rect.height < 24: continue
                if rect.width <= 42 and rect.height <= 42 and 0.85 <= rect.width/max(rect.height,1) <= 1.18: continue
                nimg += 1
                fn = 'g%d_p%d_%d.png' % (rid, pno, nimg)
                if fn in files:
                    inter = pymupdf.Rect(rect) & vis
                    area = inter.width*inter.height if (inter.width>0 and inter.height>0) else 0
                    hits.append((fn, pno, tuple(round(v,1) for v in rect), round(rect.width,1), round(rect.height,1),
                                 tuple(round(v,1) for v in vis), round(area,0), round(rect.width*rect.height,0)))
    for h in hits:
        print("  ", h[0], "| rect", h[2], "%.0fx%.0f"%(h[3],h[4]), "| vis", h[5], "| 交面积", h[6], "/ 总面积", h[7])
    miss = [f for f in files if f not in [h[0] for h in hits]]
    if miss: print("  未复现(编号已漂移):", miss)
    print("  全卷图数", nimg)
    doc.close()
