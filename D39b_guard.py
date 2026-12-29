# -*- coding: utf-8 -*-
import os, sys, sqlite3, json
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
EX={1203066,1202862,1048129,143400,807060}
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
qids=[1851315,1851317,1851318,1851320,1851322,2173895]
for qid in qids:
    g=con.execute('SELECT COUNT(*) c FROM golden_truth WHERE qid=?',(qid,)).fetchone()['c']
    a=con.execute('SELECT COUNT(*) c FROM answers WHERE question_id=?',(qid,)).fetchone()['c']
    m=con.execute('SELECT COUNT(*) c FROM manual_block WHERE qid=?',(qid,)).fetchone()['c']
    ex=qid in EX
    print(qid,'护栏 g/a/m',g,a,m,'豁免',ex,'=>',('跳过' if (g+a+m>0 or ex) else '可修'))
con.close()
