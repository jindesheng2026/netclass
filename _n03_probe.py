# -*- coding: utf-8 -*-
import os
import sys

sys.path.insert(0, r"E:\jin\netclass")
os.chdir(r"E:\jin\netclass")
import app

rid = 733485
for n in (267, 268, 269, 275, 276, 277, 282, 283):
    fn = 'p733485_%d.png' % n
    wmf = os.path.join(r"E:\jin\netclass\data\media\733485", 'p733485_%d.wmf' % n)
    print('-' * 50)
    print(fn, '存在', os.path.exists(os.path.join(r"E:\jin\netclass\data\media\733485", fn)),
          '有wmf', os.path.exists(wmf))
    print('  _img_px', app._img_px(rid, fn))
    print('  _img_size', app._img_size(rid, fn))
    print('  _wmf_size', app._wmf_size(rid, fn))
    try:
        print('  is_formula', app._wmf_is_formula(rid, fn))
    except Exception as e:
        print('  is_formula err', e)
    print('  ink', app._ink_ratio(rid, fn))
    print('  kind', app._img_kind(rid, fn))
