# -*- coding: utf-8 -*-
import sqlite3, os, sys
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
g=lambda t: db.execute('SELECT COUNT(*) FROM '+t).fetchone()[0]
print('total',g('questions'),'pool',g('questions WHERE pickable=1'),
      'golden',g('golden_truth'),'answers',g('answers'),'manual',g('manual_block'))
db.close()
