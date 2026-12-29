# -*- coding: utf-8 -*-
import sys, os, glob
sys.path.insert(0, r'E:\jin\netclass')

for rid in (741543, 740720, 737739):
    md = r'E:\jin\netclass\data\media\%d' % rid
    fs = sorted(glob.glob(md + r'\*'))
    print('rid%d 文件数 %d' % (rid, len(fs)))
    if rid == 741543:
        for f in fs:
            b = os.path.basename(f)
            if 'p16' in b or 'p17' in b or 'p3_' in b:
                print('   ', b, os.path.getsize(f))
