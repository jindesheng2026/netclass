# -*- coding: utf-8 -*-
"""D437 step1: 全库图片尺寸索引（只读 PNG/JPEG 头，快）"""
import os
import struct
import sqlite3
import json
import time

MED = r"E:\jin\netclass\data\media"
OUT = r"E:\jin\netclass\data\export\_d437_sizes.jsonl"


def png_wh(p):
    with open(p, 'rb') as f:
        b = f.read(33)
    if len(b) < 24 or b[:8] != b'\x89PNG\r\n\x1a\n':
        return None
    w, h = struct.unpack('>II', b[16:24])
    return (w, h)


def jpg_wh(p):
    with open(p, 'rb') as f:
        head = f.read(2)
        if head != b'\xff\xd8':
            return None
        while True:
            b = f.read(1)
            if not b:
                return None
            if b != b'\xff':
                continue
            m = f.read(1)
            while m == b'\xff':
                m = f.read(1)
            if m in (b'\xd8', b'\xd9'):
                continue
            ln = f.read(2)
            if len(ln) < 2:
                return None
            n = struct.unpack('>H', ln)[0]
            if m in (b'\xc0', b'\xc1', b'\xc2', b'\xc3'):
                d = f.read(5)
                if len(d) < 5:
                    return None
                h, w = struct.unpack('>HH', d[1:5])
                return (w, h)
            f.seek(n - 2, 1)


t0 = time.time()
n = 0
rows = []
for d in os.listdir(MED):
    dd = os.path.join(MED, d)
    if not os.path.isdir(dd) or not d.isdigit():
        continue
    for fn in os.listdir(dd):
        low = fn.lower()
        p = os.path.join(dd, fn)
        wh = None
        try:
            if low.endswith('.png'):
                wh = png_wh(p)
            elif low.endswith(('.jpg', '.jpeg')):
                wh = jpg_wh(p)
        except Exception:
            wh = None
        if wh:
            rows.append({'r': int(d), 'f': fn, 'w': wh[0], 'h': wh[1], 'z': os.path.getsize(p)})
        n += 1
        if n % 200000 == 0:
            print(' scanned', n, '%.0fs' % (time.time() - t0), flush=True)

with open(OUT, 'w', encoding='utf-8') as f:
    for r in rows:
        f.write(json.dumps(r, ensure_ascii=False) + '\n')
print('files', n, 'with size', len(rows), '%.0fs' % (time.time() - t0))
