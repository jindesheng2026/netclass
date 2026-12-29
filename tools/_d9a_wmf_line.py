# -*- coding: utf-8 -*-
"""检查 #13577 的关键 wmf 的文字/线条分布，决定是否用线条数做排除"""
import os, sys, struct
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config

D = os.path.join(config.MEDIA_DIR, '31777')
files = sorted(f for f in os.listdir(D) if f.lower().endswith('.wmf'))
pick = [f for f in files if any(k in f for k in ('_072', '_073', '_074', '_078', '_080'))]
pick = pick[:25] + files[:10]

def info(p):
    b = open(p, 'rb').read(60000)
    off = (22 if b[:4] == b'\xd7\xcd\xc6\x9a' else 0) + 18
    txt = line = other = 0
    kinds = {}
    while off + 6 <= len(b):
        size, func = struct.unpack_from('<IH', b, off)
        if size < 3:
            break
        if func == 0x0A32:
            txt += 1
        elif func in (0x0324, 0x0325, 0x0418, 0x0213):
            line += 1
        else:
            other += 1
            kinds[hex(func)] = kinds.get(hex(func), 0) + 1
        off += size * 2
        if func == 0:
            break
    return txt, line, other, kinds

for f in pick:
    t, l, o, k = info(os.path.join(D, f))
    print(f, 'txt=%d line=%d other=%d' % (t, l, o), sorted(k.items(), key=lambda x: -x[1])[:4])
