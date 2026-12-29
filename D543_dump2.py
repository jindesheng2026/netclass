# -*- coding: utf-8 -*-
import os,sys,sqlite3,json
ROOT=r'E:\jin\netclass'; os.chdir(ROOT); sys.path.insert(0,ROOT)
import config
c=sqlite3.connect(config.DB_PATH); c.row_factory=sqlite3.Row
for qid in (1779349,1912396,1924191):
 q=c.execute("SELECT * FROM questions WHERE id=?",(qid,)).fetchone()
 print('='*76)
 if not q: print(qid,'不在库'); continue
 for k in ('id','resource_id','seq','qtype','stem','options','answer','analysis','images','has_answer','kp'):
    if k in q.keys() and q[k] is not None and str(q[k])!='':
        print(f'  {k}: {q[k]}')
 g=c.execute('SELECT count(*) FROM golden_truth WHERE qid=?',(qid,)).fetchone()[0]
 a=c.execute('SELECT count(*) FROM answers WHERE question_id=?',(qid,)).fetchone()[0]
 m=c.execute('SELECT count(*) FROM manual_block WHERE qid=?',(qid,)).fetchone()[0]
 r=c.execute('SELECT path FROM resources WHERE id=?',(q['resource_id'],)).fetchone()
 print(f'  护栏 GT{g}/ANS{a}/MB{m} | 源卷: {r["path"] if r else "无"}')
 md=os.path.join('data','media',str(q['resource_id']))
 if os.path.isdir(md):
    for fn in json.loads(q['images']):
        fp=os.path.join(md,fn); print('   图',fn,os.path.exists(fp),os.path.getsize(fp) if os.path.exists(fp) else '-')
c.close()
