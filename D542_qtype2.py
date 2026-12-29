# -*- coding: utf-8 -*-
import os,sys,sqlite3
ROOT=r'E:\jin\netclass'; os.chdir(ROOT); sys.path.insert(0,ROOT)
import config
c=sqlite3.connect(config.DB_PATH); c.row_factory=sqlite3.Row
for r in c.execute("SELECT id,seq,qtype,substr(stem,1,40) s,substr(answer,1,20) a FROM questions WHERE resource_id=737664 ORDER BY seq"):
    print(r['id'],r['seq'],r['qtype'],'|',r['s'],'| ans:',r['a'])
c.close()
