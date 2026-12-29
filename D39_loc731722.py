# -*- coding: utf-8 -*-
import os, sys, sqlite3
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
p=con.execute('SELECT path FROM resources WHERE id=731722').fetchone()['path']
print('EXISTS',os.path.exists(p),p)
for q in con.execute('SELECT id,seq,qtype,answer,has_answer,stem FROM questions WHERE resource_id=731722 ORDER BY seq'):
    print(q['seq'],q['id'],q['qtype'],repr(q['answer']),'|',(q['stem'] or '')[:42])
con.close()
