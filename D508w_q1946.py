# -*- coding: utf-8 -*-
import os,sys,sqlite3
ROOT=r'E:\jin\netclass'; os.chdir(ROOT); sys.path.insert(0,ROOT)
import config
c=sqlite3.connect(config.DB_PATH); c.row_factory=sqlite3.Row
q=c.execute("SELECT id,stem,options,answer,analysis,images FROM questions WHERE id=1946199").fetchone()
print('STEM:',repr(q['stem']))
print('OPTS:',repr(q['options']))
print('ANSWER:',repr(q['answer']))
print('ANA:',repr(q['analysis']))
print('IMGS:',repr(q['images']))
c.close()
