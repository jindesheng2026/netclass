# -*- coding: utf-8 -*-
import os, sys, sqlite3
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
c=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH,uri=1)
for code in ('D36-FIX-ANSWER','D36-HOLD-R02'):
    n=c.execute("SELECT COUNT(*),COUNT(DISTINCT qid) FROM q_review_log WHERE code=?",(code,)).fetchone()
    print(code,n[0],'条',n[1],'题')
hold=c.execute("SELECT COUNT(*) FROM quality_flags WHERE flag='issue_r02' AND active=1").fetchone()[0]
print('issue_r02 active 留档:',hold)
c.close()
