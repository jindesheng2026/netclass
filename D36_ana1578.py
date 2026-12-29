# -*- coding: utf-8 -*-
import os,sqlite3,sys
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
c=sqlite3.connect(config.DB_PATH); c.row_factory=sqlite3.Row
q=c.execute('SELECT analysis FROM questions WHERE id=1291578').fetchone()
print(repr(q['analysis']))
c.close()
