# -*- coding: utf-8 -*-
import os, sys, sqlite3
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True)
print('total',con.execute('SELECT COUNT(*) FROM questions').fetchone()[0])
for c in ('is_final','pickable','has_answer'):
    print(c, con.execute(f'SELECT COUNT(*) FROM questions WHERE {c}=1').fetchone()[0])
print('review D39-FIX-MISMATCH:', con.execute("SELECT COUNT(*) FROM q_review_log WHERE code='D39-FIX-MISMATCH'").fetchone()[0])
for r in con.execute("SELECT action,COUNT(*) FROM q_review_log WHERE code='D39-FIX-MISMATCH' GROUP BY action"):
    print(' ',r[0],r[1])
con.close()
