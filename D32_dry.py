# -*- coding: utf-8 -*-
import sqlite3, os, sys, re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
R=[1266571,2180546,1730499,1730500,1738384,1756071,1738390,1738918,1700119,1701999,1084225]
cmp=re.compile(r'([^\s＞＜＝=][^\s＞＜＝=]{0,6})\s*([＜＞＝=])\s*([^\s＞＜＝=][^\s＞＜＝=]{0,6})')
for qid in R:
    q=db.execute("SELECT stem,answer FROM questions WHERE id=?",(qid,)).fetchone()
    s=q['stem'] or ''
    print('#%d ans=[%s]'%(qid,q['answer']))
    for m in cmp.finditer(s):
        print('   ',repr(s[max(0,m.start()-10):m.end()+10]),'sym=',m.group(2))
db.close()
