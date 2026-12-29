# -*- coding: utf-8 -*-
import sqlite3, os, sys
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
db.row_factory=sqlite3.Row
IDS=[1729264,1729288,2181974]
ph='%s'%','.join('?'*len(IDS))
g=set(x[0] for x in db.execute(f"SELECT qid FROM golden_truth WHERE qid IN ({ph})",IDS))
an=set(x[0] for x in db.execute(f"SELECT question_id FROM answers WHERE question_id IN ({ph})",IDS))
mb=set(x[0] for x in db.execute(f"SELECT qid FROM manual_block WHERE qid IN ({ph})",IDS))
print('护栏 golden',g,'answers',an,'manual',mb)
q=db.execute("SELECT analysis FROM questions WHERE id=1729288").fetchone()
print('1729288 analysis 粘连?', '2x+y+3z=5①3x' in (q['analysis'] or ''))
print(q['analysis'])
db.close()
