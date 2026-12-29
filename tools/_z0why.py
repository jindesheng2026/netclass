# -*- coding: utf-8 -*-
import sys, os, re, sqlite3, traceback
sys.path.insert(0, r"E:\jin\netclass")
import pymupdf, pdfplumber
import textkit
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
targets = [("17648","g17648_p2_11.png"),("17648","g17648_p4_14.png"),("13251","p13251_p3_3.png"),("13144","p13144_p1_6.png"),("13233","p13233_p1_1.png"),("51553","g51553_p1_1.png")]
pat = re.compile(r"^(?:p|g)(\d+)_p(\d+)_(\d+)\.png$")
for rid, fn in targets:
    m = pat.match(fn)
    page = int(m.group(2)); k = int(m.group(3))
    row = c.execute("select path,ext,name from resources where id=?", (rid,)).fetchone()
    path = row[0]
    print("\n=== %s %s 页%d 序号%d | %s" % (rid, fn, page, k, row[2][:40]))
    if not os.path.exists(path): print("  源文件不存在"); continue
    doc = pymupdf.open(path)
    try:
        pno = page-1; pg = doc[pno]
        with pdfplumber.open(path) as pdf:
            pl = pdf.pages[pno]; figs = textkit._page_figure_rects(pg, pl.width, pl.height)
        print("  该页图框数 %d，页面 %.0fx%.0f" % (len(figs), pl.width, pl.height))
        if k-1 < len(figs):
            r = figs[k-1]
            print("  第%d框 = (%.1f, %.1f, %.1f, %.1f) 宽%.1f 高%.1f" % (k, r[0],r[1],r[2],r[3], r[2]-r[0], r[3]-r[1]))
            clip = pymupdf.Rect(r[0],r[1],r[2],r[3]) & pg.rect
            print("  与页框求交后 宽%.1f 高%.1f" % (clip.width, clip.height))
            try:
                pix = pg.get_pixmap(clip=clip, dpi=300)
                out = r"E:\jin\netclass\data\export\_re_%s" % fn
                pix.save(out)
                print("  重裁 -> %d 字节 %dx%d" % (os.path.getsize(out), pix.width, pix.height))
            except Exception as e:
                print("  渲染异常:", type(e).__name__, e)
        else:
            print("  序号越界（该页只有 %d 个图框）" % len(figs))
    except Exception:
        traceback.print_exc()
    finally:
        doc.close()
