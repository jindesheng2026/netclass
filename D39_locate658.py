# -*- coding: utf-8 -*-
import os, sys, sqlite3, fitz, re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
rid=738283
r=con.execute('SELECT path FROM resources WHERE id=?',(rid,)).fetchone()
d=fitz.open(r['path'])
# 学生版 p1-7 找关键词
for i in range(0,7):
    t=d[i].get_text()
    if '不等式' in t:
        print('--- 学生版 p%d 含不等式'%(i+1))
        for ln in [x.strip() for x in t.splitlines() if x.strip()]:
            if any(k in ln for k in ['不等式','1．','2．','3．','4．','下列','必然','随机','不可能']) or re.match(r'^\d+[．.]',ln):
                print('   ',ln[:40])
d.close(); con.close()
