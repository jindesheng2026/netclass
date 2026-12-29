# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, r'E:\jin\netclass')
import db
import pymupdf as fitz

OUT = r'E:\jin\netclass\data\export'
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    for qid, rid, keys in ((1955499, 737996, [u'平方根与算术平方根', u'易错', u'立方根']),
                           (1784928, 737741, None)):
        r = c.execute('select path,name,ext from resources where id=?', (rid,)).fetchone()
        print('\n#%d %s | %s' % (qid, r[1], r[0]))
        if keys is None:
            continue
        doc = fitz.open(r[0])
        print('  页数', len(doc))
        hits = []
        for i, pg in enumerate(doc):
            t = pg.get_text()
            n = sum(1 for k in keys if k in t)
            if n >= 1:
                hits.append((i, n))
        print('  命中', [(h[0] + 1, h[1]) for h in hits][:10])
        for i, n in hits[:3]:
            pix = doc[i].get_pixmap(dpi=170)
            fn = os.path.join(OUT, 'q%d_pg%d_20261214.png' % (qid, i + 1))
            pix.save(fn); print('   →', fn)
        doc.close()
