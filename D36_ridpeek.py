# -*- coding: utf-8 -*-
import sqlite3, os, sys, re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
for rid in (733837,733855,39573):
    print('\n########## rid',rid)
    for q in db.execute("SELECT id,qtype,stem,answer,analysis,options FROM questions WHERE resource_id=? AND pickable=1 LIMIT 6",(rid,)):
        print('--- #%d [%s]'%(q['id'],q['qtype']))
        print('  S:',repr((q['stem'] or '')[:90]))
        print('  A:',repr((q['answer'] or '')[:110]))
        print('  N:',repr((q['analysis'] or '')[:50]))
db.close()
