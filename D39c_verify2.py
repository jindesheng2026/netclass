# -*- coding: utf-8 -*-
import os, sys, sqlite3, json
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
for qid in (1865968,2126101):
    q=con.execute('SELECT * FROM questions WHERE id=?',(qid,)).fetchone()
    lg=con.execute("SELECT code,action,uid FROM q_review_log WHERE qid=? ORDER BY at DESC LIMIT 1",(qid,)).fetchone()
    opt=json.loads(q['options']) if q['options'] else []
    im=json.loads(q['images']) if q['images'] else []
    print('='*60)
    print(qid,'qtype',q['qtype'],'has_answer',q['has_answer'],'ans',repr(q['answer']),'imgs',im)
    print('opt',[o[:12] for o in opt],'log',lg['code'],lg['action'],lg['uid'])
    print('ana:',(q['analysis'] or '')[:120])
con.close()
