# -*- coding: utf-8 -*-
import os, sys, sqlite3, re, fitz
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True)
r=con.execute('SELECT path FROM resources WHERE id=?',(743367,)).fetchone()
d=fitz.open(r[0]); print('页数',len(d))
for i,p in enumerate(d):
    t=p.get_text(); tag='解析' if '解析版' in t else '学生'
    if any(k in t for k in ['必然事件','随机事件','降水概率','奖券','次品']):
        print('p%d[%s]'%(i+1,tag))
        for ln in [x.strip() for x in t.splitlines() if x.strip()]:
            if any(k in ln for k in ['必然','随机','不可能','概率','奖券','次品','降水']): print('   ',ln[:46])
d.close(); con.close()
