# -*- coding: utf-8 -*-
u"""诊断：某卷某页的「图 bbox」与「文字行 bbox」对齐关系"""
import sqlite3, sys, re, os
import pymupdf
sys.stdout.reconfigure(encoding='utf-8')
c = sqlite3.connect(r'data\app.db', timeout=300)
RID = int(sys.argv[1]) if len(sys.argv) > 1 else 742769
path = c.execute('SELECT path FROM resources WHERE id=?', (RID,)).fetchone()[0]
if not os.path.isabs(path):
    path = os.path.join(r'E:\jin\netclass', path)
doc = pymupdf.open(path)
print(u'卷%d %s 共 %d 页' % (RID, os.path.basename(path), doc.page_count))
for pno in range(min(4, doc.page_count)):
    page = doc[pno]
    imgs = page.get_image_info(xrefs=True)
    print(u'\n== 第%d页 ==' % (pno + 1))
    for im in imgs:
        print(u'  IMG bbox=(%.0f,%.0f)-(%.0f,%.0f) w=%.0f h=%.0f' % (
            im['bbox'][0], im['bbox'][1], im['bbox'][2], im['bbox'][3],
            im['bbox'][2] - im['bbox'][0], im['bbox'][3] - im['bbox'][1]))
    d = page.get_text('dict')
    for bi, b in enumerate(d['blocks']):
        if b['type'] != 0:
            continue
        for li, ln in enumerate(b.get('lines', [])):
            t = ''.join(s['text'] for s in ln['spans']).strip()
            if not t:
                continue
            if re.match(r'^[A-D][．.]', t) or u'（' in t[:6] or len(t) < 12:
                print(u'  TXT L%d y=(%.0f-%.0f) x=(%.0f-%.0f) %s' % (
                    len(d['blocks']), ln['bbox'][1], ln['bbox'][3], ln['bbox'][0], ln['bbox'][2], t[:40]))
