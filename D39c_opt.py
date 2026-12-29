# -*- coding: utf-8 -*-
import os, sys, sqlite3, json
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
for qid in (2129415,2124430,2090702,1916202,2135522,1947007):
    q=con.execute('SELECT qtype,options,images,has_answer,pickable,is_final FROM questions WHERE id=?',(qid,)).fetchone()
    opt=json.loads(q['options']) if q['options'] else []
    im=json.loads(q['images']) if q['images'] else []
    print(qid,'qtype=',q['qtype'],'has_ans=',q['has_answer'],'pick=',q['pickable'],'final=',q['is_final'],'opts=',len(opt),'imgs=',len(im))
    print('  opt:',[o[:30] for o in opt])
con.close()
