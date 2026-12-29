# -*- coding: utf-8 -*-
"""扫全库 PDF：找出「双页拼版」卷（MediaBox 是两页并排，CropBox 只留左半页）。

这类卷按 CropBox 渲染时，落在右半页的图一律被裁成 0 字节（页面上一片破图），
文字不受影响，所以题数看上去正常，只有图形丢失。

用法：python tools/find_dualspread_pdf.py
产出：data/双页拼版PDF_清单.csv、data/_dualspread.json
"""
import csv
import json
import os
import sqlite3
import sys

import pymupdf

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
pymupdf.TOOLS.mupdf_display_errors(False) if hasattr(pymupdf, 'TOOLS') else None


def main():
    c = sqlite3.connect('data/app.db')
    rows = c.execute("select id, path, name, question_count from resources "
                     "where lower(ext)='.pdf' order by id").fetchall()
    print('PDF 卷 %d 份' % len(rows), flush=True)
    hits = []
    bad = 0
    for i, (rid, path, name, qn) in enumerate(rows, 1):
        if not os.path.exists(path):
            bad += 1
            continue
        try:
            doc = pymupdf.open(path)
            if doc.page_count == 0:
                doc.close()
                continue
            pg = doc[0]
            mw, cw = pg.mediabox.width, pg.cropbox.width
            mh, ch = pg.mediabox.height, pg.cropbox.height
            nimg = sum(len(p.get_images()) for p in doc)
            doc.close()
        except Exception:
            bad += 1
            continue
        if cw > 0 and mw / cw >= 1.4:
            hits.append((rid, os.path.basename(path)[:70], round(mw, 0), round(cw, 0),
                         round(mh, 0), round(ch, 0), nimg, qn or 0))
        if i % 2000 == 0:
            print('  %d/%d 双页拼版已命中 %d' % (i, len(rows), len(hits)), flush=True)
    print('双页拼版 %d 卷（打不开/不在盘 %d 份）' % (len(hits), bad), flush=True)
    json.dump([h[0] for h in hits], open('data/_dualspread.json', 'w', encoding='utf-8'))
    with open('data/双页拼版PDF_清单.csv', 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['卷ID', '文件名', 'MediaBox宽', 'CropBox宽', 'MediaBox高', 'CropBox高', '图对象数', '题数'])
        w.writerows(hits)


if __name__ == '__main__':
    main()
