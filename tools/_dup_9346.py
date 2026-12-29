# -*- coding: utf-8 -*-
import os, sys, sqlite3, datetime
ROOT = r'E:\jin\netclass'
sys.path.insert(0, ROOT); os.chdir(ROOT)
sys.stdout.reconfigure(encoding='utf-8')
c = sqlite3.connect(os.path.join(ROOT, 'data', 'app.db'), timeout=60)
c.row_factory = sqlite3.Row
TODAY = '20261211'
for i in (2086709, 2086710, 2086690, 2086694, 2086702, 2086708, 2086698, 2086699, 2086706, 2086717, 2086718):
    q = c.execute('SELECT id,seq,pickable,substr(stem,1,40) s FROM questions WHERE id=?', (i,)).fetchone()
    print(u'#%s seq=%s pickable=%s | %s' % (q['id'], q['seq'], q['pickable'], (q['s'] or '').replace('\n', ' ')))
