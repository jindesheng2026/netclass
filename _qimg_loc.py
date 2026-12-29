# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, r'E:\jin\netclass')
import db
import pymupdf as fitz

OUT = r'E:\jin\netclass\data\export'
QID, RID = 2246981, 742343
KEYS = [u'将纸片', u'折叠', u'∠1', u'∠2', u'A′']

with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    p = c.execute('select path,name from resources where id=?', (RID,)).fetchone()[0]

print(p)
doc = fitz.open(p)
print('页数', len(doc))
hits = []
for i, pg in enumerate(doc):
    t = pg.get_text()
    n = sum(1 for k in KEYS if k in t)
    if n >= 2:
        hits.append((i, n))
print('命中', [(h[0] + 1, h[1]) for h in hits])
for i, n in hits:
    pix = doc[i].get_pixmap(dpi=180)
    fn = os.path.join(OUT, 'q%d_pg%d_20261214.png' % (QID, i + 1))
    pix.save(fn); print(' →', fn)
    # 该页所有图片对象的 bbox
    imgs = doc[i].get_images(full=True)
    print('   页内图片对象', len(imgs))
    for xref, *_ in imgs[:10]:
        try:
            bb = doc[i].get_image_bbox(fitz.Rect(), xref) if False else doc[i].get_image_bbox(xref)
        except Exception:
            try:
                bb = doc[i].get_image_bbox((xref, 0)) if False else None
            except Exception:
                bb = None
        print('     xref', xref, 'bbox', bb)
doc.close()
