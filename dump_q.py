# -*- coding: utf-8 -*-
import os,sys,sqlite3,json
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
QS=[int(x) for x in sys.argv[1:]]
for q in QS:
    r=db.execute('SELECT id,resource_id,seq,qtype,pickable,has_answer,stem,options,answer,analysis,images FROM questions WHERE id=?',(q,)).fetchone()
    if not r:
        print('#%s 不在库'%q); continue
    print('='*110)
    print('#%s rid=%s seq=%s qt=%s pk=%s ha=%s'%(r[0],r[1],r[2],r[3],r[4],r[5]))
    print('STEM:',repr(r[6]))
    print('OPT :',repr(r[7]))
    print('ANS :',repr(r[8]))
    print('ANA :',repr(r[9]))
    print('IMG :',r[10])
db.close()
