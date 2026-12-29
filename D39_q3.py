# -*- coding: utf-8 -*-
import os, sys, sqlite3, fitz
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
r=con.execute('SELECT path FROM resources WHERE id=738283').fetchone()
d=fitz.open(r['path'])
t=d[7].get_text()+d[8].get_text()
import re
# 取第3题到第4题之间
idx=t.find('3．下列式子中，属于不等式')
print(t[idx:idx+700])
d.close(); con.close()
