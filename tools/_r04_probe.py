# -*- coding: utf-8 -*-
import sqlite3, re, sys
sys.path.insert(0, r'E:\jin\netclass\tools')
import issue_scan as IS

c = sqlite3.connect(r'E:\jin\netclass\data\app.db')
c.row_factory = sqlite3.Row
r = c.execute("SELECT id,resource_id,stem,answer,analysis FROM questions WHERE id=1143131").fetchone()
print('答案:', (r['answer'] or '')[:80])
print('\n解析全文（%d 字）:' % len(r['analysis'] or ''))
print(r['analysis'])

# 找出重复句
SPLIT = re.compile(u'[。；;！？!?\\n．.]')
segs = [s.strip() for s in SPLIT.split(r['analysis'] or '') if len(s.strip()) >= 12]
from collections import Counter
dup = [(s, n) for s, n in Counter(segs).items() if n > 1]
print('\n重复句：')
for s, n in dup:
    print('  x%d  %s' % (n, s[:70]))
print('\npy_ana_dup 判定：', IS.py_ana_dup(r['stem'], r['answer'], r['analysis']))
c.close()
