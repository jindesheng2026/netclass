# -*- coding: utf-8 -*-
"""看讲义卷同目录文件与文末是否自带答案。"""
import os
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = r"E:\jin\netclass"
sys.path.insert(0, ROOT)
os.chdir(ROOT)
import db
import textkit

for rid in (13, 606, 51227):
    r = db.q1("SELECT path,name FROM resources WHERE id=?", (rid,))
    d = os.path.dirname(r['path'])
    print('=== %d %s' % (rid, r['name'][:46]))
    print('  目录:', d)
    try:
        fs = os.listdir(d)
        print('  同目录 %d 个文件:' % len(fs))
        for f in fs[:12]:
            print('    -', f)
    except Exception as e:
        print('  列目录失败', e)
    try:
        lines = textkit.extract_text_lines(r['path'])[0]
        tail = [re.sub(r'【IMG:[^】]*】', '[图]', x) for x in lines[-8:]]
        print('  文末 8 行:')
        for t in tail:
            print('    |', t[:90])
    except Exception as e:
        print('  读不出', e)
    print()
