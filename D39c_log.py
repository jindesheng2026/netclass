# -*- coding: utf-8 -*-
import os, sys, sqlite3, glob
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True)
for r in con.execute("SELECT detail IS NULL, COUNT(*) FROM q_review_log WHERE code='D39-FIX-MISMATCH' GROUP BY 1"):
    print('日志',r[0],r[1])
for qid in (1482665,1857022,2129415,2135522):
    n=con.execute('SELECT COUNT(*) FROM q_review_log WHERE qid=?',(qid,)).fetchone()[0]
    print(qid,'日志条数',n)
con.close()
for d in sorted(glob.glob(os.path.join(config.DATA_DIR,'backup','d39c*'))):
    print('备份',os.path.basename(d),len(glob.glob(d+'/*.json')))
