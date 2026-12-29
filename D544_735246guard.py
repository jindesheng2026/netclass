# -*- coding: utf-8 -*-
import os,sys,sqlite3,json
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
rows=db.execute('SELECT * FROM questions WHERE resource_id=735246 ORDER BY seq,id').fetchall()
ids=[r['id'] for r in rows]; ph=','.join('?'*len(ids))
g=set(x[0] for x in db.execute(f"SELECT qid FROM golden_truth WHERE qid IN ({ph})",ids))
an=set(x[0] for x in db.execute(f"SELECT question_id FROM answers WHERE question_id IN ({ph})",ids))
mb=set(x[0] for x in db.execute(f"SELECT qid FROM manual_block WHERE qid IN ({ph})",ids))
EX={1203066,1202862,1048129,143400,807060}
for r in rows:
    gd=r['id'] in g or r['id'] in an or r['id'] in mb or r['id'] in EX
    print('#%d seq%s [%s] pick=%d ha=%d 护栏=%s'%(r['id'],r['seq'],r['qtype'],r['pickable'],r['has_answer'],'Y' if gd else 'N'))
db.close()
