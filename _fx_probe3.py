# -*- coding: utf-8 -*-
import sys, os, sqlite3, traceback
sys.path.insert(0, r'E:\jin\netclass'); os.chdir(r'E:\jin\netclass')
sys.stdout.reconfigure(encoding='utf-8')
import textkit
import pymupdf, pdfplumber
c = sqlite3.connect(r'data\app.db', timeout=60)
p = c.execute('SELECT path FROM resources WHERE id=743366').fetchone()[0]
md = r'E:\jin\netclass\data\media\743366'
doc = pymupdf.open(p)
with pdfplumber.open(p) as pdf:
    page = pdf.pages[8]
    imgs = []
    try:
        rows = textkit._rows_xaware(page, doc[8], 8, 'p743366', md, imgs)
        print(u'xaware 行数 %d，图 %d' % (len(rows), len(imgs)))
        for r in rows[:14]:
            print(u'  |', r[0][:100])
    except Exception:
        traceback.print_exc()
doc.close()
