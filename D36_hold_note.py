# -*- coding: utf-8 -*-
import os,sqlite3,sys,datetime
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
c=sqlite3.connect(config.DB_PATH); c.row_factory=sqlite3.Row
qid=144464
for r in c.execute('SELECT rowid,* FROM quality_flags WHERE qid=?',(qid,)):
    print('FLAG',dict(r))
for r in c.execute('SELECT rowid,* FROM q_issue_tags WHERE qid=?',(qid,)):
    print('TAG',dict(r))
c.close()
