# -*- coding: utf-8 -*-
"""定位原卷页并裁图"""
import sys, os, re
sys.path.insert(0, r'E:\jin\netclass')
import db
import pymupdf as fitz

OUT = r'E:\jin\netclass\data\export'
JOBS = [
    (1946009, 737638, '已知 m = 3 +1', ['m²', 'm² + mn', '求代数式']),
    (1873596, 732706, 'x+', ['二元一次方程', '若 x', '可以是']),
    (1850643, 731688, '单项式', ['同类项', '单项式', 'ax+b']),
    (2133733, 740999, '有相同的解', ['有相同的解', 'a 和 b 的值']),
    (2132140, 740277, '把下列各数的序号', ['把下列各数的序号', '分数集合', '非负整数集合']),
]

def find_pdf(path):
    if os.path.exists(path):
        return path
    d = os.path.dirname(path)
    if os.path.isdir(d):
        base = os.path.basename(path)
        for f in os.listdir(d):
            if f.startswith(base[:18]):
                return os.path.join(d, f)
    return None

with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    for qid, rid, _s, keys in JOBS:
        r = c.execute('select path,ext,name from resources where id=?', (rid,)).fetchone()
        p = find_pdf(r[0])
        print('\n#%d %s desc=%s' % (qid, r[2], p))
        if not p:
            print('  找不到文件'); continue
        try:
            doc = fitz.open(p)
        except Exception as e:
            print('  打不开', e); continue
        hits = []
        for i, pg in enumerate(doc):
            t = pg.get_text()
            n = sum(1 for k in keys if k in t)
            if n >= 2:
                hits.append((i, n))
        print('  页数', len(doc), '命中页', [(h[0] + 1, h[1]) for h in hits][:8])
        if not hits:
            continue
        i = max(hits, key=lambda x: x[1])[0]
        pg = doc[i]
        rect = pg.rect
        # 题干关键词定位
        r0 = None
        for k in keys[1:]:
            got = pg.search_for(k)
            if got:
                r0 = got[0]; break
        if r0 is None:
            clip = rect
        else:
            y0 = max(rect.y0, r0.y0 - 130)
            y1 = min(rect.y1, r0.y1 + 330)
            clip = fitz.Rect(rect.x0, y0, rect.x1, y1)
        pix = pg.get_pixmap(dpi=220, clip=clip)
        fn = os.path.join(OUT, 'q%d_p%d_20261214.png' % (qid, i + 1))
        pix.save(fn)
        print('  裁剪页%d → %s (%dx%d)' % (i + 1, fn, pix.width, pix.height))
        doc.close()
