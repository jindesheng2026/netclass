# -*- coding: utf-8 -*-
import os, sys, sqlite3, re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
for rid in [731722,737681,737860]:
    qs=con.execute("SELECT id,seq,stem,answer,analysis FROM questions WHERE resource_id=? ORDER BY seq",(rid,)).fetchall()
    print('='*70); print('rid%s 题数%d'%(rid,len(qs)))
    for q in qs:
        ana=re.sub(r'\s+',' ',q['analysis'] or '')
        print(' seq#%s #%s ans=%s | %s || ANA:%s'%(q['seq'],q['id'],repr(q['answer']), (q['stem'] or '')[:26],ana[:42]))
con.close()
