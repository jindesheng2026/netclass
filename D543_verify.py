# -*- coding: utf-8 -*-
import os,sys,sqlite3,json
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect(config.DB_PATH,uri=True); con.row_factory=sqlite3.Row
QIDS=[1946723,1912396,1779349,1924191]
for qid in QIDS:
    q=con.execute('SELECT stem,options,answer,analysis,images,qtype FROM questions WHERE id=?',(qid,)).fetchone()
    print('='*60); print(qid,'qtype',q['qtype'])
    print(' STEM:',repr(q['stem'])[:130])
    print(' OPTIONS:',q['options'])
    print(' ANSWER:',repr(q['answer']))
    print(' IMAGES:',q['images'])
    print(' ANA:',repr(q['analysis'])[:90])
    b=con.execute('SELECT count(*) c FROM _pool_del_bak_full WHERE qid=?',(qid,)).fetchone()['c']
    l=con.execute('SELECT count(*) c FROM q_review_log WHERE qid=? AND uid=?',(qid,'d543')).fetchone()['c']
    print(' 留档',b,'日志',l)
print('--- d543 日志汇总 ---')
for r in con.execute("SELECT qid,code,action FROM q_review_log WHERE uid='d543' ORDER BY qid"):
    print(r['qid'],r['code'],r['action'])
con.close()
