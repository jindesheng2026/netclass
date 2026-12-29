# -*- coding: utf-8 -*-
import os, sys, sqlite3, json
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
CHK=[1482665,1857022,1881139,1947038,1947007,2090702,2127105,2135522,2148023,2129415,2124430,1916202]
for qid in CHK:
    q=con.execute('SELECT qtype,answer,analysis,images,options,has_answer FROM questions WHERE id=?',(qid,)).fetchone()
    opt=json.loads(q['options']) if q['options'] else []
    im=json.loads(q['images']) if q['images'] else []
    print('='*60)
    print(qid,q['qtype'],'has=',q['has_answer'],'ans=',repr(q['answer']),'opt=',len(opt),'imgs=',len(im))
    print('  解析头:',(q['analysis'] or '（空）')[:70])
con.close()
