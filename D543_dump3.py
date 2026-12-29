# -*- coding: utf-8 -*-
import os,sys,sqlite3,json
ROOT=r'E:\jin\netclass'; os.chdir(ROOT); sys.path.insert(0,ROOT)
import config
c=sqlite3.connect(config.DB_PATH); c.row_factory=sqlite3.Row
for qid in (1924191,1779349):
    q=c.execute("SELECT * FROM questions WHERE id=?",(qid,)).fetchone()
    print('='*76, qid)
    for k in ('resource_id','seq','qtype','stem','options','answer','analysis','images','kp'):
        if q[k] is not None and str(q[k])!='': print(f'  {k}: {q[k]}')
c.close()
