# -*- coding: utf-8 -*-
import sys, os, sqlite3, json
sys.path.insert(0, r"E:\jin\netclass")
import pymupdf
con = sqlite3.connect(r"E:\jin\netclass\data\app.db")
path = con.execute("select path from resources where id='51553'").fetchone()[0]
doc = pymupdf.open(path)
for pno in range(len(doc)):
    page = doc[pno]
    print("页%d 可见区 %s 图数 %d" % (pno+1, tuple(round(v,1) for v in page.rect), len(page.get_images(full=True))))
    for i, img in enumerate(page.get_images(full=True), 1):
        for r in page.get_image_rects(img[0]):
            print("    #%d xref%d %.0fx%.0f @(%.0f,%.0f)" % (i, img[0], r.width, r.height, r.x0, r.y0))
    try:
        dr = page.get_drawings()
        print("    矢量绘制 %d 条" % len(dr))
    except Exception as e:
        print("    drawings err", e)
doc.close()
print("\n卷51553 的题：")
for r in con.execute("select id,seq,stem,images from questions where resource_id=51553 order by seq"):
    print("  #%s seq%s %s" % (r[0], r[1], (r[2] or '')[:90].replace('\n',' ')))
    print("     图", r[3])
