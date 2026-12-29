# -*- coding: utf-8 -*-
import os, sys, sqlite3, json
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
EX={1203066,1202862,1048129,143400,807060}
con=sqlite3.connect(config.DB_PATH); con.row_factory=sqlite3.Row
for qid in (2258472,1850154):
    r=con.execute("SELECT * FROM questions WHERE id=?",(qid,)).fetchone()
    if not r: print(qid,'不在库'); continue
    d=dict(r)
    g=con.execute("SELECT 1 FROM golden_truth WHERE qid=?",(qid,)).fetchone()
    a=con.execute("SELECT 1 FROM answers WHERE question_id=?",(qid,)).fetchone()
    m=con.execute("SELECT 1 FROM manual_block WHERE qid=?",(qid,)).fetchone()
    print(qid,'rid',d['resource_id'],'EX',qid in EX,'golden',bool(g),'answers',bool(a),'manual',bool(m))
con.close()
