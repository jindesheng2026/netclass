# -*- coding: utf-8 -*-
import os,sqlite3,re,sys
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
c=sqlite3.connect(config.DB_PATH); c.row_factory=sqlite3.Row
for qid in [152938,1571168,1571427,1571468,144464]:
    q=c.execute('SELECT stem,answer,images FROM questions WHERE id=?',(qid,)).fetchone()
    imgs=re.findall(r'【IMG:([^】]+)】',q['stem'] or '')
    print(qid,'stem IMG:',imgs,'| images字段:',q['images'])
c.close()
