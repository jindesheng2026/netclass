# -*- coding: utf-8 -*-
import os,sys,sqlite3
ROOT=r'E:\jin\netclass'; os.chdir(ROOT); sys.path.insert(0,ROOT)
import config
c=sqlite3.connect(config.DB_PATH); c.row_factory=sqlite3.Row
for q in c.execute("SELECT id,seq,stem,analysis FROM questions WHERE resource_id=738157 ORDER BY seq"):
    print('='*70,'#',q['id'],'seq',q['seq'])
    print(' STEM:',q['stem'])
    print(' ANA:',(q['analysis'] or '')[:200])
c.close()
