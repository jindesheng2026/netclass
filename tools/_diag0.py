# -*- coding: utf-8 -*-
import os, re, sys, csv
sys.path.insert(0, r"E:\jin\netclass")
import pymupdf, pdfplumber
import textkit

rows = list(csv.DictReader(open(r"E:\jin\netclass\data\export\硬错误图_57张清单_20261205.csv", encoding="utf-8-sig")))
bad = [r for r in rows if r["问题"] in ("0字节","无法打开")]
seen = set()
for r in bad:
    rid, fn = r["卷id"], r["文件名"]
    if (rid, fn) in seen: continue
    seen.add((rid, fn))
    m = re.match(r"^[a-z]*_?(\d+)_p(\d{1,3})_(\d{1,3})\.(png|jpe?g)$", fn)
    if not m:
        print("跳过(命名不符)", rid, fn); continue
    pno, k = int(m.group(2)), int(m.group(3))
    row = __import__("sqlite3").connect(r"E:\jin\netclass\data\app.db").execute("select path,ext from resources where id=?", (rid,)).fetchone()
    if not row: print("无资源", rid); continue
    path, ext = row
    if ext.lower() != ".pdf":
        print("%-6s %-24s 源=%s 非PDF，需另法" % (rid, fn, ext)); continue
    try:
        doc = pymupdf.open(path)
        with pdfplumber.open(path) as pdf:
            page = pdf.pages[pno-1]
            figs = textkit._page_figure_rects(doc[pno-1], page.width, page.height)
        print("%-6s %-22s 第%d页 共%d个图框, 取第%d个 -> %s" % (rid, fn, pno, len(figs), k, figs[k-1] if k<=len(figs) else "越界"))
        if k <= len(figs):
            x0,y0,x1,y1 = figs[k-1]
            print("      矩形宽高 %.2f x %.2f" % (x1-x0, y1-y0))
        doc.close()
    except Exception as e:
        print(rid, fn, "ERR", type(e).__name__, e)
