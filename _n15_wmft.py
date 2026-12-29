# -*- coding: utf-8 -*-
import os
import sys

sys.path.insert(0, r"E:\jin\netclass")
os.chdir(r"E:\jin\netclass")
import app

cases = [(736273, 'p736273_035'), (736273, 'p736273_036'), (736273, 'p736273_041'),
         (733485, 'p733485_282'), (16979, 'p16979_140'), (27990, 'p27990_010')]
for rid, base in cases:
    p = os.path.join(r"E:\jin\netclass\data\media", str(rid), base + '.wmf')
    print(rid, base, 'wmf', os.path.exists(p), 'text_only', app._wmf_text_only(p) if os.path.exists(p) else None,
          'flag_formula', app._wmf_is_formula(rid, base + '.png'),
          'box', app._wmf_size(rid, base + '.png'))
