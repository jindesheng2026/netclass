# -*- coding: utf-8 -*-
"""扫一批 PDF，统计双栏检出情况（只读，不写库）"""
import sys
sys.path.insert(0, r'E:\jin\netclass')
import os
import pdfplumber
import textkit as T
import db

rows = db.qall("""SELECT r.id, r.path FROM resources r WHERE r.ext='.pdf' AND r.question_count>=8
                  ORDER BY r.id DESC LIMIT 60""")
hit = []
for r in rows:
    p = r['path']
    if not p or not os.path.exists(p):
        continue
    try:
        with pdfplumber.open(p) as pdf:
            n = 0
            tot = min(3, len(pdf.pages))
            for page in pdf.pages[:tot]:
                if T._gutter_x(page):
                    n += 1
            print('rid %-8s %d/%d 页双栏  %s' % (r['id'], n, tot, os.path.basename(p)[:40]))
            if n:
                hit.append(r['id'])
    except Exception as e:
        print('rid %-8s ERR %s' % (r['id'], e))
print('双栏卷:', hit)
