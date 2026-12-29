# -*- coding: utf-8 -*-
import os,sys,sqlite3,json
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
KEEP={1057068,1057069,1057070,1057071,1057072,1057073,1057074}
DEL=[1057066,1057067,1057075,2157766,1057079,2157767,2157768,1057084,1057086,1057087,1057088,1057089,1057090,1057091,1057092,1057093,1057094,1057095,1057096,1057097,1057098,1057100,1057101,1057102,1057103,1057104,1057107,1057108,1057109]
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
ph=','.join('?'*len(DEL))
left=db.execute(f'SELECT id FROM questions WHERE id IN ({ph})',DEL).fetchall()
print('应删仍在库:',[x[0] for x in left])
for k in KEEP:
    r=db.execute('SELECT pickable,has_answer FROM questions WHERE id=?',(k,)).fetchone()
    print('KEEP #%s'%k, r)
bak=db.execute(f'SELECT count(*) FROM _pool_del_bak_full WHERE qid IN ({ph})',DEL).fetchone()[0]
log=db.execute(f'SELECT count(*) FROM q_review_log WHERE qid IN ({ph}) AND uid=?',DEL+['d544']).fetchone()[0]
print('留档表',bak,'日志',log)
rc=db.execute('SELECT question_count,answer_count FROM resources WHERE id=16150').fetchone()
print('resources 16150 题/答',rc)
print('pool',db.execute('SELECT count(*) FROM questions WHERE pickable=1').fetchone()[0])
db.close()
