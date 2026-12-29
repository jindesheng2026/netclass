# -*- coding: utf-8 -*-
import os
import struct


def counts(p):
    with open(p, 'rb') as f:
        b = f.read(40000)
    off = 22 if b[:4] == b'\xd7\xcd\xc6\x9a' else 0
    off += 18
    txt = line = poly = 0
    while off + 6 <= len(b):
        try:
            size, func = struct.unpack_from('<IH', b, off)
        except Exception:
            break
        if size < 3:
            break
        if func == 0x0A32:
            txt += 1
        elif func in (0x0324, 0x0325, 0x0418, 0x0213, 0x041B, 0x061C):
            line += 1
        off += size * 2
        if func == 0:
            break
    return txt, line


D = r"E:\jin\netclass\data\media"
for rid, bs in ((736273, ['896', '899', '035', '040', '892']), (733485, ['282', '277']),
                (16979, ['140']), (27990, ['010']), (733796, ['026'])):
    for b0 in bs:
        p = os.path.join(D, str(rid), 'p%d_%s.wmf' % (rid, b0))
        if os.path.exists(p):
            print(rid, b0, counts(p))
