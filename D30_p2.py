# -*- coding: utf-8 -*-
import sqlite3, os, sys
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
for Q in (1264431,):
    r=db.execute("SELECT * FROM questions WHERE id=?",(Q,)).fetchone()
    if not r: print('题不存在',Q); continue
    for k in r.keys(): print(f'{k}: {r[k]}')
    print('\n护栏 golden',db.execute("SELECT COUNT(*) FROM golden_truth WHERE qid=?",(Q,)).fetchone()[0],
          'answers',db.execute("SELECT COUNT(*) FROM answers WHERE question_id=?",(Q,)).fetchone()[0],
          'manual',db.execute("SELECT COUNT(*) FROM manual_block WHERE qid=?",(Q,)).fetchone()[0])
db.close()
