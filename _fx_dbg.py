# -*- coding: utf-8 -*-
u"""单页调试：直接跑 _rows_xaware，看每行归位结果"""
import sys, os, tempfile, sqlite3
sys.path.insert(0, r'E:\jin\netclass')
sys.stdout.reconfigure(encoding='utf-8')
import pymupdf, pdfplumber
import textkit
RID = int(sys.argv[1]); PNO = int(sys.argv[2]) - 1
c = sqlite3.connect(r'data\app.db', timeout=300)
path = c.execute('SELECT path FROM resources WHERE id=?', (RID,)).fetchone()[0]
if not os.path.isabs(path):
    path = os.path.join(r'E:\jin\netclass', path)
tmp = tempfile.mkdtemp()
doc = pymupdf.open(path)
with pdfplumber.open(path) as pdf:
    page = pdf.pages[PNO]
    imgs = []
    rows = textkit._rows_xaware(page, doc[PNO], PNO, 'dbg', tmp, imgs)
for r in rows:
    print(u'[y=%.0f-%.0f] %s' % (r[1], r[2], r[0][:160]))
print(u'\n生成图 %d 张: %s' % (len(imgs), imgs))
