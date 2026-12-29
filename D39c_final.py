# -*- coding: utf-8 -*-
import os, sys, sqlite3, json
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
Q=[1482665,1482719,1482741,1483000,1857022,1879457,1881139,1881144,1881899,1956964,
 1947038,1947007,2090702,2127105,2135522,2148023,2148040,2129415,2124430]
for qid in Q:
    q=con.execute('SELECT qtype,answer,analysis,images,options,has_answer FROM questions WHERE id=?',(qid,)).fetchone()
    opt=json.loads(q['options']) if q['options'] else []
    im=json.loads(q['images']) if q['images'] else []
    print(qid,q['qtype'],'has=',q['has_answer'],'ans=',repr(q['answer'])[:42],'opt=',len(opt),'imgs=',len(im),'ana=',len(q['analysis'] or ''))
# 日志计数
n=con.execute("SELECT COUNT(*) c FROM q_review_log WHERE code='D39-FIX-MISMATCH' AND uid='d39'").fetchone()[0]
print('D39 日志累计条数:',n)
con.close()
