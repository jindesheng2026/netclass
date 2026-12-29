# -*- coding: utf-8 -*-
import os, sys, sqlite3, csv
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
rows=list(csv.reader(open(os.path.join(ROOT,'scratch','D39','D39_mismatch_strong.csv'),encoding='utf-8-sig')))[1:]
ids=[int(r[0]) for r in rows]
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
out=os.path.join(ROOT,'scratch','D39','D39_mismatch_strong_full.txt')
with open(out,'w',encoding='utf-8') as f:
    for qid in ids:
        q=con.execute('SELECT id,resource_id,stem,options,answer,analysis FROM questions WHERE id=?',(qid,)).fetchone()
        f.write('='*72+'\n')
        f.write('#%s rid%s ans=%s\n'%(qid,q['resource_id'],repr(q['answer'])))
        f.write('STEM: %s\n'%(q['stem'] or ''))
        f.write('OPTS: %s\n'%(q['options'] or ''))
        f.write('ANA: %s\n'%(q['analysis'] or ''))
print('written',out,len(ids))
con.close()
