# -*- coding: utf-8 -*-
import sqlite3, os, sys, json
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
for qid in (1905626,1905632,2187134,1937352,2187128,2187085,1775322):
    q=db.execute("SELECT * FROM questions WHERE id=?",(qid,)).fetchone()
    if not q: print(qid,'不存在'); continue
    print('='*90)
    print(f"#{q['id']} rid{q['resource_id']} seq{q['seq']} {q['qtype']} pick={q['pickable']} ha={q['has_answer']} ans={q['answer']}")
    print('题干:',(q['stem'] or '')[:160])
    print('选项:',(q['options'] or '')[:120])
    print('解析:',(q['analysis'] or '')[:160])
    print('图:',(q['images'] or '')[:120])
db.close()
