# -*- coding: utf-8 -*-
import os, sys, sqlite3
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True)
qid=1872655
print('golden',con.execute('SELECT count(*) c FROM golden_truth WHERE qid=?',(qid,)).fetchone()[0])
print('answers',con.execute('SELECT count(*) c FROM answers WHERE question_id=?',(qid,)).fetchone()[0])
print('manual',con.execute('SELECT count(*) c FROM manual_block WHERE qid=?',(qid,)).fetchone()[0])
con.close()
