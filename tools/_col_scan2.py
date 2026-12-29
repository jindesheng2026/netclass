# -*- coding: utf-8 -*-
"""扫 PDF 找双栏：多档 min_gap 试，统计命中"""
import sys
sys.path.insert(0, r'E:\jin\netclass')
import os
import pdfplumber
import textkit as T
import db

N = int(sys.argv[1]) if len(sys.argv) > 1 else 120
rows = db.qall("""SELECT r.id, r.path FROM resources r WHERE r.ext='.pdf' AND r.question_count>=8
                  ORDER BY r.id DESC LIMIT %d""" % N)
hit = []
for r in rows:
    p = r['path']
    if not p or not os.path.exists(p):
        continue
    try:
        with pdfplumber.open(p) as pdf:
            best = None
            tot = min(2, len(pdf.pages))
            for page in pdf.pages[:tot]:
                for mg in (24, 16):
                    g = T._gutter_x(page, min_gap=mg)
                    if g:
                        best = (mg, g)
                        break
                if best:
                    break
            if best:
                hit.append((r['id'], best[0], round(best[1], 1), os.path.basename(p)[:38]))
                print('rid %-8s gap>=%d at %.0f  %s' % (r['id'], best[0], best[1], os.path.basename(p)[:38]))
    except Exception:
        pass
print('命中 %d / %d' % (len(hit), N))
