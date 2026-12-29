# -*- coding: utf-8 -*-
"""D447 影响面扫描：图数>6 的公式卷题里，哪些图会落进 app.py「宽≥400 高≥300 宽高比<3」插图档"""
import json
import os
import re
import sqlite3
from concurrent.futures import ProcessPoolExecutor

DB = r"E:\jin\netclass\data\app.db"
MEDIA = r"E:\jin\netclass\data\media"
FLAG = r"E:\jin\netclass\data\flag_formula"
IMG_RE = re.compile(r'【IMG:([^】]+)】')


def wmf_box(rid, fn):
    import struct
    root = os.path.splitext(fn)[0]
    d = os.path.join(MEDIA, str(rid))
    for e in ('.wmf', '.emf'):
        p = os.path.join(d, root + e)
        if not os.path.exists(p):
            continue
        try:
            b = open(p, 'rb').read(64)
            if e == '.wmf':
                if len(b) < 22 or struct.unpack('<I', b[:4])[0] != 0x9AC6CDD7:
                    continue
                l, t, r, bo, inch = struct.unpack('<hhhhh', b[6:16])
                if inch <= 0:
                    continue
                return ((r - l) * 96 // inch, (bo - t) * 96 // inch)
            else:
                if len(b) < 40 or struct.unpack('<I', b[:4])[0] != 1:
                    continue
                l, t, r, bo = struct.unpack('<iiii', b[24:40])
                return (int((r - l) * 96 / 2540.0), int((bo - t) * 96 / 2540.0))
        except Exception:
            continue
    return None


def one(row):
    qid, rid, stem = row
    names = IMG_RE.findall(stem or '')
    if len(names) <= 6:
        return None
    from PIL import Image
    hit = []
    for fn in names:
        nm = fn
        if nm.lower().endswith(('.wmf', '.emf')):
            nm = os.path.splitext(nm)[0] + '.png'
        if not os.path.exists(os.path.join(MEDIA, str(rid), nm)):
            continue
        box = wmf_box(rid, nm)
        if not box or not box[1] or box[1] > 60:
            continue
        try:
            with Image.open(os.path.join(MEDIA, str(rid), nm)) as im:
                w, h = im.size
        except Exception:
            continue
        if w >= 400 and h >= 300 and w / float(h or 1) < 3.0:
            hit.append((nm, w, h, box[0], box[1]))
    return (qid, rid, len(names), hit) if hit else None


def main():
    c = sqlite3.connect(DB)
    c.execute('PRAGMA busy_timeout=900000')
    flags = []
    for f in os.listdir(FLAG):
        try:
            with open(os.path.join(FLAG, f), 'r', encoding='utf-8') as h:
                if h.read(1) == '1':
                    flags.append(int(f))
        except Exception:
            pass
    print('公式卷', len(flags))
    fs = set(flags)
    rows = c.execute("select id,resource_id,stem from questions where pickable=1 "
                     "and stem like '%【IMG:%'").fetchall()
    print('在池含图题', len(rows))
    rows = [r for r in rows if r[1] in fs]
    print('其中公式卷', len(rows))
    out = []
    with ProcessPoolExecutor(max_workers=8) as ex:
        for r in ex.map(one, rows, chunksize=200):
            if r:
                out.append(r)
    print('命中题数', len(out))
    print('涉及卷数', len({r[1] for r in out}))
    print('命中图数', sum(len(r[3]) for r in out))
    boxes = {}
    for r in out:
        for h in r[3]:
            k = (h[3], h[4])
            boxes[k] = boxes.get(k, 0) + 1
    print('外框分布', sorted(boxes.items(), key=lambda x: -x[1])[:12])
    json.dump(out, open(r"E:\jin\netclass\data\_n05_hit.json", 'w', encoding='utf-8'), ensure_ascii=False)
    print('样例：')
    for r in out[:15]:
        print(' ', r[0], 'rid', r[1], '图数', r[2], r[3][:3])


if __name__ == '__main__':
    main()
