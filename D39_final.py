# -*- coding: utf-8 -*-
import os, sys, sqlite3
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
for qid in (2259458,):
    q=con.execute('SELECT stem,answer,analysis FROM questions WHERE id=?',(qid,)).fetchone()
    print('#%s\n stem:%s\n ans:%s\n ana:%s'%(qid,q['stem'],q['answer'],q['analysis']))
# 基线
tot=con.execute('SELECT count(*) c FROM questions').fetchone()[0]
pool=con.execute("SELECT count(*) c FROM questions WHERE pickable=1").fetchone()[0]
g=con.execute('SELECT count(*) c FROM golden_truth').fetchone()[0]
a=con.execute('SELECT count(*) c FROM answers').fetchone()[0]
m=con.execute('SELECT count(*) c FROM manual_block').fetchone()[0]
print('\n基线 total',tot,'pool',pool,'golden',g,'answers',a,'manual',m)
con.close()
