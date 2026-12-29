# -*- coding: utf-8 -*-
import os, sys, sqlite3
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True)
for qid in (2258897,1845174):
    g=con.execute('SELECT count(*) c FROM golden_truth WHERE qid=?',(qid,)).fetchone()[0]
    a=con.execute('SELECT count(*) c FROM answers WHERE question_id=?',(qid,)).fetchone()[0]
    m=con.execute('SELECT count(*) c FROM manual_block WHERE qid=?',(qid,)).fetchone()[0]
    print(qid,'golden',g,'answers',a,'manual',m)
con.close()
