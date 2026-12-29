# -*- coding: utf-8 -*-
import os, sys, sqlite3, json
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
for qid in (1482665,1482719,1482741,1483000):
    q=con.execute('SELECT qtype,options,images,analysis FROM questions WHERE id=?',(qid,)).fetchone()
    opt=json.loads(q['options']) if q['options'] else []
    im=json.loads(q['images']) if q['images'] else []
    print(qid,'qtype=',q['qtype'],'opts=',len(opt),'imgs=',im)
    print('  解析头:',(q['analysis'] or '')[:90])
con.close()
