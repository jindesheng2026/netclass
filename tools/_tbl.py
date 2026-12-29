# -*- coding: utf-8 -*-
import sqlite3, os, sys
sys.stdout.reconfigure(encoding='utf-8')
c = sqlite3.connect(os.path.join(r'E:\jin\netclass\data', 'app.db'))
for t in ('quality_flags', 'q_review_log', 'questions'):
    print(t, [r[1] for r in c.execute('PRAGMA table_info(%s)' % t)])
