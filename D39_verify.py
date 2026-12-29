# -*- coding: utf-8 -*-
import os, sys, sqlite3
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect(config.DB_PATH); con.row_factory=sqlite3.Row
for qid in (2258472,1850154):
    r=con.execute("SELECT id,stem,analysis,answer,has_answer FROM questions WHERE id=?",(qid,)).fetchone()
    print('##',qid); print('stem:',r['stem']); print('ana:',r['analysis'][:160]); print('ans:',r['answer'])
    log=con.execute("SELECT code,action,at FROM q_review_log WHERE qid=? ORDER BY id DESC LIMIT 1",(qid,)).fetchone()
    print('log:',dict(log) if log else None)
print('=== 基线 ===')
print('total',con.execute("SELECT COUNT(*) c FROM questions").fetchone()['c'])
print('pool',con.execute("SELECT COUNT(*) c FROM questions WHERE pickable=1").fetchone()['c'])
print('golden',con.execute("SELECT COUNT(*) c FROM golden_truth").fetchone()['c'])
print('answers',con.execute("SELECT COUNT(*) c FROM answers").fetchone()['c'])
print('manual',con.execute("SELECT COUNT(*) c FROM manual_block").fetchone()['c'])
con.close()
