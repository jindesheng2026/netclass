# -*- coding: utf-8 -*-
"""看 _img_size 返回的 pt 高、位图高，与视觉字高的关系"""
import os, sys, sqlite3
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE)
import app as A

for rid in (31777, 40350, 44502):
    print('--- rid', rid)
    for fn in ('p31777_072.png', 'p31777_078.png', 'p31777_073.png',
               'p40350_024.png', 'p40350_025.png',
               'p44502_003.png', 'p44502_005.png'):
        if not fn.startswith('p%d_' % rid):
            continue
        print('  ', fn, 'px', A._img_px(rid, fn), 'pt(wmf外框)', A._img_size(rid, fn))
