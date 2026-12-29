# -*- coding: utf-8 -*-
"""诊断 g 前缀 0 字节图：定位其在 PDF 中的真实图框与可见性

用法：python tools\_g0_diag.py [卷id...]
"""
import sys, os, re, json, sqlite3

APP = r"E:\jin\netclass"
sys.path.insert(0, APP)
import pymupdf

MEDIA = os.path.join(APP, "data", "media")
PAT = re.compile(r'^g(\d+)_p(\d+)_(\d+)\.png$')


def page_imgs(page):
    """按 pdfimg.lines_with_images 的过滤规则返回 [(n_global_offset, rect, xref)]"""
    out = []
    for img in page.get_images(full=True):
        xref = img[0]
        for rect in page.get_image_rects(xref):
            if rect.width < 24 or rect.height < 24:
                continue
            if rect.width <= 42 and rect.height <= 42 and 0.85 <= rect.width / max(rect.height, 1) <= 1.18:
                continue
            out.append((rect, xref))
    return out


def main():
    vols = [int(x) for x in sys.argv[1:]] or [17648, 17786, 51553, 51550]
    con = sqlite3.connect(os.path.join(APP, "data", "app.db"))
    con.row_factory = sqlite3.Row
    for rid in vols:
        row = con.execute("select id,name,path from resources where id=?", (rid,)).fetchone()
        md = os.path.join(MEDIA, str(rid))
        zeros = sorted([f for f in os.listdir(md) if f.lower().endswith('.png')
                        and os.path.getsize(os.path.join(md, f)) == 0]) if os.path.isdir(md) else []
        print("=" * 78)
        print("卷 %s %s" % (rid, (row['name'] or '')[:46]))
        print("  0 字节 %d 张" % len(zeros))
        doc = pymupdf.open(row['path'])
        nglobal = 0
        seen = {}
        for pno, page in enumerate(doc, 1):
            for rect, xref in page_imgs(page):
                nglobal += 1
                seen[(pno, nglobal)] = (rect, page.rect, xref)
        for fn in zeros:
            m = PAT.match(fn)
            if not m:
                print("   %-26s 文件名不含页码序号" % fn); continue
            pno, n = int(m.group(2)), int(m.group(3))
            key = (pno, n)
            if key not in seen:
                print("   %-26s 该页图数不足（现最多 %d 张），编号漂移"
                      % (fn, max([k[1] for k in seen if k[0] == pno], default=0)))
                continue
            rect, vis, xref = seen[key]
            inter = pymupdf.Rect(rect) & vis
            area = inter.width * inter.height if (inter.width > 0 and inter.height > 0) else 0
            full = rect.width * rect.height
            ratio = area / full if full else 0
            verdict = "可见可切" if ratio > 0.35 else ("部分可见" if ratio > 0.01 else "完全不可见")
            print("   %-26s p%d 第%2d张 %.0fx%.0f @(%.0f,%.0f) 交%.0f%% %s"
                  % (fn, pno, n, rect.width, rect.height, rect.x0, rect.y0, ratio * 100, verdict))
        doc.close()
    con.close()


if __name__ == '__main__':
    main()
