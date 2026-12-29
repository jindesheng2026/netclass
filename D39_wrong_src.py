# -*- coding: utf-8 -*-
import os, sys, sqlite3, fitz
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
for rid in [731722,732020,732182,734800,737671,737681,738306,732074,732902,733078,733079,736100,737673,737672,737665,737860,737901,737919,738278,738283,738455,743367]:
    r=con.execute('SELECT path,name,ext FROM resources WHERE id=?',(rid,)).fetchone()
    if not r: print(rid,'无卷'); continue
    ok=os.path.exists(r['path'])
    pg=''
    if ok and r['ext']=='pdf':
        try:
            d=fitz.open(r['path']); pg='页数%d'%len(d); d.close()
        except Exception as e: pg='打开失败'
    print('rid%s 可读=%s %s | %s'%(rid,ok,pg,r['path'][-50:]))
con.close()
