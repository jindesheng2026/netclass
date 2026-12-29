# -*- coding: utf-8 -*-
import os,sys,sqlite3
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
cols=[r[1] for r in con.execute('PRAGMA table_info(questions)')]
print(cols)
for c in ('pickable','has_answer','txt_bad','opts_bad','cond_bad'):
    if c in cols:
        print(c, con.execute(f'SELECT COUNT(*) FROM questions WHERE {c}=1').fetchone()[0])
print('total', con.execute('SELECT COUNT(*) FROM questions').fetchone()[0])
con.close()
