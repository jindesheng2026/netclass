# -*- coding: utf-8 -*-
import sqlite3, os, sys, json
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
for t in ('_pool_del_bak_full','_d518_bak','_review_bak','question_clean_archive','q_review_log'):
    cols=[r[1] for r in db.execute(f"PRAGMA table_info({t})")]
    n=db.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
    print(t, n, cols)
# d607_sp backup 目录内容
bd=os.path.join(config.DATA_DIR,'backup')
for d in sorted(os.listdir(bd)):
    p=os.path.join(bd,d)
    if os.path.isdir(p):
        print('DIR',d, os.listdir(p)[:6])
db.close()
