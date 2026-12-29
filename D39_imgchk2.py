# -*- coding: utf-8 -*-
import os, sys, sqlite3, json
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True)
for qid in (1857021,1947090):
    q=con.execute('SELECT resource_id,images,answer,has_answer FROM questions WHERE id=?',(qid,)).fetchone()
    print(qid,'rid',q[0],'ans',repr(q[2]),'has',q[3],'images',q[1])
con.close()
