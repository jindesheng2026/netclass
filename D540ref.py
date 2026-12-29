# -*- coding: utf-8 -*-
import os,sys,sqlite3
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
for q in [153051,153193,153200]:
    r=db.execute('SELECT * FROM questions WHERE id=?',(q,)).fetchone()
    if not r: print(q,'NA'); continue
    print('='*60)
    print(f"#{r['id']} [{r['qtype']}] ha={r['has_answer']}")
    print('STEM:',repr((r['stem'] or '')[:200]))
    print('ANS :',repr(r['answer']))
    print('ANA :',repr((r['analysis'] or '')[:200]))
db.close()
