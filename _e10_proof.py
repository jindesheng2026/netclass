# -*- coding: utf-8 -*-
"""核证：把卷内答案段里出现 √/× 的行，与该题所在板块并列打印"""
import re
import sys
import sqlite3

sys.path.insert(0, '.')
import config
from _e10_verify import doc_text

c = sqlite3.connect(config.DB_PATH, timeout=30)
c.execute('PRAGMA busy_timeout=900000')
for rid in [int(x) for x in sys.argv[1:]] or [43133, 43136]:
    p = c.execute('SELECT path,name FROM resources WHERE id=?', (rid,)).fetchone()
    print('\n######## 卷%d %s' % (rid, p[1]))
    t = doc_text(p[0])
    print('卷内文本 %d 字' % len(t))
    for ln in t.splitlines():
        s = ln.strip()
        if not s:
            continue
        if re.search(r'[√×✓✗]', s) and len(s) < 60:
            print('   [符号行] %s' % s)
c.close()
