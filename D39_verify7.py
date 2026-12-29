# -*- coding: utf-8 -*-
import os, sys, sqlite3, json
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
DONE=[1960658,1960524,1961193,1946858,1881683,1879452,1914481]
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
for qid in DONE:
    q=con.execute('SELECT * FROM questions WHERE id=?',(qid,)).fetchone()
    ana=q['analysis'] or ''
    print('#%s ans=%s has=%s 解析首句=%s | 残留他题变量? %s'%(
        qid,repr(q['answer']),q['has_answer'],ana[:24],
        'AB' if ('A = 5x' in ana or '方程组' in ana and '故选' not in ana[-20:]) else 'ok'))
con.close()
