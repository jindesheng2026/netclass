# -*- coding: utf-8 -*-
import os,sys,sqlite3
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
r=db.execute('SELECT id,pickable,has_answer,answer,analysis,txt_bad,txt_reason FROM questions WHERE id=1648094').fetchone()
print('回读:',r[0],'pk',r[1],'ha',r[2],'ans',repr(r[3]),'txt_bad',r[5])
print('reason:',r[6])
print('ana 含0+1+1=0:', '0+1+1＝0' in (r[4] or ''))
t=db.execute('SELECT COUNT(*) FROM questions').fetchone()[0]
p=db.execute('SELECT COUNT(*) FROM questions WHERE pickable=1').fetchone()[0]
print('total',t,'pool',p)
for x in db.execute("SELECT code,action,uid FROM q_review_log WHERE qid=1648094 ORDER BY id DESC LIMIT 3"):
    print('log',x)
db.close()
