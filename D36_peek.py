# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, csv
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
rows=list(csv.DictReader(open(r'E:\jin\netclass\scratch\D36\D36_narr_noval.csv',encoding='utf-8-sig')))
peek=[r for r in rows if r['signal']=='peek']
print('peek',len(peek))
for r in peek:
    q=db.execute("SELECT * FROM questions WHERE id=?",(r['qid'],)).fetchone()
    print('\n#%s rid%s [%s] ans_len=%s'%(q['id'],q['resource_id'],q['qtype'],len(q['answer'] or '')))
    print('  S:',repr((q['stem'] or '')[:95]))
    print('  A:',repr((q['answer'] or '')[:130]))
    print('  N:',repr((q['analysis'] or '')[:50]))
db.close()
