# -*- coding: utf-8 -*-
import os,sys,sqlite3,json
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH,uri=True); con.row_factory=sqlite3.Row
cols=[r[1] for r in con.execute('PRAGMA table_info(questions)')]
print('questions 列:',cols)
# 在池标记候选
for c in cols:
    if c in ('pickable','active','pool','status','disabled','deleted'):
        n=con.execute(f'SELECT count(*) c FROM questions WHERE {c}=1').fetchone()['c']
        print(f'  {c}=1:',n)
print('总题量',con.execute('SELECT count(*) c FROM questions').fetchone()['c'])
# 护栏表
for t in ('golden_truth','answers','manual_block','_pool_del_bak_full','q_review_log'):
    try:
        n=con.execute(f'SELECT count(*) c FROM {t}').fetchone()['c']; print('表',t,n)
    except Exception as e: print('表',t,'缺',e)
con.close()
