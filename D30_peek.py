# -*- coding: utf-8 -*-
import sqlite3, os, sys, json
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
Q=1905626
r=db.execute("SELECT * FROM questions WHERE id=?",(Q,)).fetchone()
if not r: print('题不存在'); db.close(); sys.exit()
for k in r.keys():
    v=r[k]
    print(f'{k}: {v}')
print('\n--- 护栏 ---')
print('golden',db.execute("SELECT COUNT(*) FROM golden_truth WHERE qid=?",(Q,)).fetchone()[0])
print('answers',db.execute("SELECT COUNT(*) FROM answers WHERE question_id=?",(Q,)).fetchone()[0])
print('manual',db.execute("SELECT COUNT(*) FROM manual_block WHERE qid=?",(Q,)).fetchone()[0])
db.close()
