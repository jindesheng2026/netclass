# -*- coding: utf-8 -*-
import sqlite3, os, sys, re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
ids=[87077,1096645,1127849,1276595,1730052,1039313,1040908,1064949,1692685]
for i in ids:
    q=db.execute("SELECT id,qtype,stem,answer,analysis,pickable,has_answer FROM questions WHERE id=?",(i,)).fetchone()
    if not q: print(i,'不在'); continue
    print(f"#{q['id']} {q['qtype']} pick={q['pickable']} ha={q['has_answer']} ans={(q['answer'] or '')[:40]}")
    print('  stem:',(q['stem'] or '')[:100])
    print('  ana :',(q['analysis'] or '')[:80])
    print('-'*90)
db.close()
