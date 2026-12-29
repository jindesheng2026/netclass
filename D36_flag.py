# -*- coding: utf-8 -*-
import os, sys, sqlite3
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
c=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH,uri=1)
for t in ('q_issue_tags','quality_flags','issue_registry'):
    print('='*50,t)
    print([r[1] for r in c.execute(f'PRAGMA table_info({t})')])
    for r in c.execute(f'SELECT * FROM {t} LIMIT 3'):
        print(dict(zip([x[1] for x in c.execute(f'PRAGMA table_info({t})')],r)))
c.close()
