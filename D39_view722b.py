# -*- coding: utf-8 -*-
import os, sys, sqlite3, fitz, re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
r=con.execute('SELECT path FROM resources WHERE id=731722').fetchone()
d=fitz.open(r['path'])
for i,p in enumerate(d):
    t=p.get_text()
    if '解析版' in t:
        print('p%d 含解析版标题'%(i+1))
# 统计每页首个题号
for i,p in enumerate(d):
    t=p.get_text(); head=[x.strip() for x in t.splitlines() if x.strip()][:2]
    if i<2 or i>29: print('p%d'%(i+1), head)
d.close(); con.close()
