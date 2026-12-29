# -*- coding: utf-8 -*-
"""D437 step4b: 扫「如图 + 小插图」候选（在池题，图数<=3），按需读图片头"""
import os
import re
import json
import struct
import sqlite3
import time

MED = r"E:\jin\netclass\data\media"
OUT = r"E:\jin\netclass\data\export\_d437_cand.jsonl"
IMG_RE = re.compile(r'【IMG:([^】]+)】')


def png_wh(p):
    try:
        with open(p, 'rb') as f:
            b = f.read(24)
        if len(b) < 24 or b[:8] != b'\x89PNG\r\n\x1a\n':
            return None
        return struct.unpack('>II', b[16:24])
    except Exception:
        return None


_cache = {}


def wh_of(rid, fn):
    k = (rid, fn)
    if k in _cache:
        return _cache[k]
    p = os.path.join(MED, str(rid), fn)
    r = None
    if os.path.exists(p):
        low = fn.lower()
        if low.endswith('.png'):
            r = png_wh(p)
        elif low.endswith(('.jpg', '.jpeg')):
            try:
                from PIL import Image
                with Image.open(p) as im:
                    r = im.size
            except Exception:
                r = None
        else:
            try:
                from PIL import Image
                with Image.open(p) as im:
                    r = im.size
            except Exception:
                r = None
    _cache[k] = r
    return r


con = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=900)
cur = con.cursor()
sql = """select q.id,q.resource_id,q.qtype,q.stem,q.options,q.analysis,q.images,q.sub as rsub
         from questions q left join resources r on r.id=q.resource_id
         where q.pickable=1 and q.stem like '%如图%' and q.images<>'[]' and q.images<>''
           and (length(q.images)-length(replace(q.images,',','')))>=0
           and (length(q.images)-length(replace(q.images,',','')))<=2"""

out = open(OUT, 'w', encoding='utf-8')
n = 0
cand = 0
t0 = time.time()
for row in cur.execute(sql):
    n += 1
    qid, rid, qtype, stem, options, analysis, images, rsub = row
    hit = []
    for field, txt in (('stem', stem), ('options', options or ''), ('analysis', analysis or '')):
        txt = txt or ''
        for m in IMG_RE.finditer(txt):
            fn = os.path.basename(m.group(1))
            wh = wh_of(rid, fn)
            if not wh:
                continue
            w, h = wh
            if not (110 <= w <= 340 and 45 <= h <= 130 and 0.18 <= h / float(w) <= 1.10):
                continue
            hit.append((field, fn, w, h, m.start(), txt))
    if not hit:
        continue
    for field, fn, w, h, pos, txt in hit:
        out.write(json.dumps({'id': qid, 'rid': rid, 'qtype': qtype, 'subject': rsub,
                              'field': field, 'img': fn, 'w': w, 'h': h,
                              'nimg': len(IMG_RE.findall(txt)),
                              'pos': pos, 'text': txt}, ensure_ascii=False) + '\n')
        cand += 1
    if n % 20000 == 0:
        print(' scan %d 题 / %d 命中  %.0fs' % (n, cand, time.time() - t0), flush=True)
out.close()
print('扫 %d 题，命中 %d 条  %.0fs' % (n, cand, time.time() - t0))
