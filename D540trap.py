# -*- coding: utf-8 -*-
import os,sys,sqlite3,re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
logs=db.execute("SELECT qid FROM q_review_log WHERE uid='d540' AND code='D540-PEEL'").fetchall()
trap=[]
for l in logs:
    r=db.execute('SELECT answer FROM questions WHERE id=?',(l['qid'],)).fetchone()
    ac=re.sub(r'[．。\s；;，,、（）()①②③④⑤]','',r['answer'] or '')
    if len(ac)<=1: trap.append((l['qid'],repr(r['answer']),ac))
print('剥后ANS塌陷(≤1有效字符)',len(trap))
for t in trap[:25]: print(t)
db.close()
