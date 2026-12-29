# -*- coding: utf-8 -*-
"""随机扫 PDF：双栏命中率 + 表格卷命中率"""
import sys
sys.path.insert(0, r'E:\jin\netclass')
import os
import random
import pdfplumber
import textkit as T
import db

N = int(sys.argv[1]) if len(sys.argv) > 1 else 300
rows = db.qall("""SELECT r.id, r.path FROM resources r WHERE r.ext='.pdf' AND r.question_count>=8
                  ORDER BY RANDOM() LIMIT %d""" % N)
col_hit = tab_hit = 0
for r in rows:
    p = r['path']
    if not p or not os.path.exists(p):
        continue
    try:
        with pdfplumber.open(p) as pdf:
            page = pdf.pages[0]
            g = T._gutter_x(page) or T._gutter_x(page, min_gap=16)
            try:
                tabs = page.extract_tables() or []
                tab = any(len(t) >= 3 and len(t[0]) >= 3 for t in tabs)
            except Exception:
                tab = False
            if g:
                col_hit += 1
                print('双栏 rid %-8s x=%.0f  %s' % (r['id'], g, os.path.basename(p)[:40]))
            if tab:
                tab_hit += 1
    except Exception:
        pass
print('样本 %d：双栏 %d，表格 %d' % (N, col_hit, tab_hit))
