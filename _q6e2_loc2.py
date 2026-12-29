# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, r'E:\jin\netclass')
import db
import pymupdf as fitz

OUT = r'E:\jin\netclass\data\export'
JOBS = [
    (1946009, '代数式', ['代数式', 'm+n', '求代数式']),
    (2133733, '解相同', ['相同的解', '同解', '则a', 'b的值']),
]
KEYS2 = {1946009: [u'指数', u'二次根式', u'化简求值'], 2133733: [u'二元一次方程组', u'应用']}

with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    for qid, _t, keys in JOBS:
        r = c.execute('select path,ext,name from resources where id=(select resource_id from questions where id=?)', (qid,)).fetchone()
        p = r[0]
        print('\n#%d %s' % (qid, p))
        doc = fitz.open(p)
        print('  页数', len(doc))
        hits = []
        for i, pg in enumerate(doc):
            t = pg.get_text()
            n = sum(1 for k in keys if k in t)
            if n >= 1:
                hits.append((i, n))
        print('  命中', [(h[0] + 1, h[1]) for h in hits][:15])
        for i, n in hits[:4]:
            pg = doc[i]
            pix = pg.get_pixmap(dpi=170)
            fn = os.path.join(OUT, 'q%d_pg%d_20261214.png' % (qid, i + 1))
            pix.save(fn)
            print('   整页%d → %s' % (i + 1, fn))
        doc.close()
