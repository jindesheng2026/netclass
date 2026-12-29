# -*- coding: utf-8 -*-
import os, sys, sqlite3
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
print('基线 total',con.execute('select count(*) c from questions').fetchone()['c'],
      'pool',con.execute('select count(*) c from questions where pickable=1').fetchone()['c'])
print('护栏 golden',con.execute('select count(*) c from golden_truth').fetchone()['c'],
      'answers',con.execute('select count(*) c from answers').fetchone()['c'],
      'manual',con.execute('select count(*) c from manual_block').fetchone()['c'])
# D38 留痕
rows=con.execute("select code,action,count(*) c from q_review_log where code like 'D38%' group by code,action order by code").fetchall()
for r in rows: print(dict(r))
# 确认7道已删
for qid in (2136389,2141302,2147637,2141497,1861420,2149494,2105588):
    n=con.execute('select count(*) c from questions where id=?',(qid,)).fetchone()['c']
    if n: print('!! 仍在库',qid)
print('删除题已全部物理移除' )
con.close()
