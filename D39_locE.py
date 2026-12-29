# -*- coding: utf-8 -*-
import os, sys, sqlite3, re, fitz
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
for rid,feats in [(732020,['不等式的个数','2x+7y']),(737665,['成立的条件','m+2','2-m'])]:
    con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True)
    r=con.execute('SELECT path FROM resources WHERE id=?',(rid,)).fetchone(); con.close()
    d=fitz.open(r[0])
    print('='*60,'rid',rid,'页数',len(d))
    for i,p in enumerate(d):
        t=p.get_text()
        tag='解析版' if '解析版' in t else ('学生版' if '学生版' in t else '?')
        if any(f in t for f in feats):
            print('  p%d[%s] %s'%(i+1,tag,[f for f in feats if f in t]))
    d.close()
