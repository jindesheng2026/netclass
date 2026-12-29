# -*- coding: utf-8 -*-
import os,sys,sqlite3
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
DEL=[2188500,2188501,1729295,1729296,1729297,1729298,1729300,1729301,1729282,1729307]
KEEP=[1729294,1729271,1729272,1729273,1729274,1729276,1729277,1729299,1729306,1729283]
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
ph=','.join('?'*len(DEL))
left=db.execute(f'SELECT id FROM questions WHERE id IN ({ph})',DEL).fetchall()
print('应删仍在库:',[x[0] for x in left])
bak=db.execute(f'SELECT count(*) FROM _pool_del_bak_full WHERE qid IN ({ph})',DEL).fetchone()[0]
log=db.execute(f'SELECT count(*) FROM q_review_log WHERE qid IN ({ph}) AND uid=?',DEL+['d544']).fetchone()[0]
print('留档',bak,'日志',log)
for k in KEEP:
    r=db.execute('SELECT pickable,has_answer FROM questions WHERE id=?',(k,)).fetchone()
    print('KEEP #%s'%k,r)
rc=db.execute('SELECT question_count,answer_count FROM resources WHERE id=735246').fetchone()
print('resources 735246 题/答',rc)
print('pool',db.execute('SELECT count(*) FROM questions WHERE pickable=1').fetchone()[0])
db.close()
