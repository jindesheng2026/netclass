# -*- coding: utf-8 -*-
import os,sys,sqlite3,json
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
for q in (1207661,1268242):
    g=db.execute('SELECT COUNT(*) FROM golden_truth WHERE qid=?',(q,)).fetchone()[0]
    a=db.execute('SELECT COUNT(*) FROM answers WHERE question_id=?',(q,)).fetchone()[0]
    m=db.execute('SELECT COUNT(*) FROM manual_block WHERE qid=?',(q,)).fetchone()[0]
    print(q,'GT/ANS/MB=',g,a,m)
db.close()
