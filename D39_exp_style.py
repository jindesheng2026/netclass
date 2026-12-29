# -*- coding: utf-8 -*-
import os, sys, sqlite3, re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True)
# 样例: 含 x² 或 x^ 的题干
for pat in ('x²','x^','x%sup','xⁿ','x^n'):
    r=con.execute("SELECT id,stem FROM questions WHERE stem LIKE ? LIMIT 3",(f'%{pat}%',)).fetchall()
    print('==',pat,len(r))
    for x in r: print('  ',x[0],repr(x[1])[:90])
con.close()
