# -*- coding: utf-8 -*-
import sqlite3, os, sys, re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
for qid in (1325759,1722717,1671275):
    q=db.execute("SELECT stem FROM questions WHERE id=?",(qid,)).fetchone()
    s=q[0]
    print('#',qid,'【',s.count('【'),'】',s.count('】'),'尾',repr(s[-25:]))
    print('  IMG尾正则',bool(re.search(r'【IMG:[^\]]*$',s)))
db.close()
