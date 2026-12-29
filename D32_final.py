# -*- coding: utf-8 -*-
import sqlite3, os, sys, glob, json
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
d=os.path.join(ROOT,'data','backup','d32_20261223_105011')
for f in sorted(glob.glob(d+'/*.json')):
    b=json.load(open(f,encoding='utf-8'))
    qid=b['id']
    q=db.execute("SELECT answer,analysis,stem FROM questions WHERE id=?",(qid,)).fetchone()
    ans_ok = (q[0] or '')==(b.get('answer') or '')
    ana_ok = (q[1] or '')==(b.get('analysis') or '')
    print('#%d ans_ok=%s ana_ok=%s'%(qid,ans_ok,ana_ok))
    print('   stem:',repr(q[2][:80]))
# 基线
c={}
c['total']=db.execute("SELECT COUNT(*) FROM questions").fetchone()[0]
c['pool']=db.execute("SELECT COUNT(*) FROM questions WHERE pickable=1").fetchone()[0]
c['golden']=db.execute("SELECT COUNT(*) FROM golden_truth").fetchone()[0]
c['answers']=db.execute("SELECT COUNT(*) FROM answers").fetchone()[0]
c['manual']=db.execute("SELECT COUNT(*) FROM manual_block").fetchone()[0]
print('基线',c)
db.close()
