# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, json
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
for rid in (733837,733855,733838,733848,15953):
    r=db.execute('SELECT id,name,path FROM resources WHERE id=?',(rid,)).fetchone()
    if not r: print(rid,'缺失'); continue
    qs=db.execute('SELECT COUNT(*) c FROM questions WHERE resource_id=? AND pickable=1',(rid,)).fetchone()['c']
    print('='*60); print(rid,'在池',qs,'|',(r['name'] or '')[:40])
    print('  路径:',os.path.exists(r['path'] or ''),(r['path'] or '')[-45:])
    med=os.path.join(config.DATA_DIR,'media',str(rid))
    if os.path.isdir(med):
        fs=os.listdir(med); print('  media文件数:',len(fs),'样例:',fs[:3])
db.close()
