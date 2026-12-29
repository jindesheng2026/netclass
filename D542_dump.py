# -*- coding: utf-8 -*-
import os,sys,sqlite3
ROOT=r'E:\jin\netclass'; os.chdir(ROOT); sys.path.insert(0,ROOT)
import config
c=sqlite3.connect(config.DB_PATH); c.row_factory=sqlite3.Row
q=c.execute("SELECT * FROM questions WHERE id=?",(1964468,)).fetchone()
if not q:
    print('不在库'); sys.exit()
for k in q.keys():
    v=q[k]
    if v is not None and str(v)!='': print(f'  {k}: {v}')
g=c.execute('SELECT count(*) FROM golden_truth WHERE qid=?',(1964468,)).fetchone()[0]
a=c.execute('SELECT count(*) FROM answers WHERE question_id=?',(1964468,)).fetchone()[0]
m=c.execute('SELECT count(*) FROM manual_block WHERE qid=?',(1964468,)).fetchone()[0]
print('护栏 GT',g,'ANS',a,'MB',m)
r=c.execute('SELECT path,name FROM resources WHERE id=?',(q['resource_id'],)).fetchone()
print('源卷:',r['path'] if r else '无')
c.close()
