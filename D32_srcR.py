# -*- coding: utf-8 -*-
import sqlite3, os, sys, csv
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
R=[1266571,2180546,1730499,1730500,1738384,1756071,1738390,1738918,1700119,1701999,1084225,1203619]
for qid in R:
    q=db.execute("SELECT resource_id,stem,answer FROM questions WHERE id=?",(qid,)).fetchone()
    r=db.execute("SELECT id,path,ext,quality,parse_status FROM resources WHERE id=?",(q['resource_id'],)).fetchone()
    exists = os.path.exists(r['path']) if r and r['path'] else False
    print('#%d rid%d ext=%s q=%s exists=%s'%(qid,q['resource_id'],r['ext'] if r else '?',r['quality'] if r else '?',exists))
    if r: print('   path:',(r['path'] or '')[:110])
db.close()
