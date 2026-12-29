# -*- coding: utf-8 -*-
import os, sys, csv, sqlite3
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
plan=list(csv.reader(open(os.path.join(ROOT,'scratch','D39','D_drift_plan.csv'),encoding='utf-8-sig')))[1:]
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
conf=[]
for p in plan:
    rid=int(p[1]); new=p[5]
    row=con.execute('SELECT id,path FROM resources WHERE path=? AND id<>?',(new,rid)).fetchone()
    if row: conf.append((rid,row['id'],new))
print('冲突卷数',len(conf))
for a,b,new in conf[:20]: print('  rid%s 占用rid%s | %s'%(a,b,new[-55:]))
con.close()
