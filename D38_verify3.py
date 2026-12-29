# -*- coding: utf-8 -*-
import os, sys, sqlite3, json
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
# 已删除确认
for qid in (2141302,2105588):
    n=con.execute('select count(*) c from questions where id=?',(qid,)).fetchone()['c']
    log=con.execute('select code,action,detail,at from q_review_log where qid=? order by id desc limit 1',(qid,)).fetchone()
    bak=con.execute('select src from _pool_del_bak_full where qid=? order by rowid desc limit 1',(qid,)).fetchone()
    print(qid,'questions=',n,'log=',dict(log) if log else None,'bak=',dict(bak) if bak else None)
# 留档题现状
for qid in (1873941,1667008):
    r=con.execute('select id,resource_id,qtype,stem,answer,analysis,images,pickable from questions where id=?',(qid,)).fetchone()
    print('='*40,'留档',qid, '存在' if r else 'MISSING')
    if r:
        print('[stem]',repr((r['stem'] or '')[:120]))
        print('[ans]',repr(r['answer']))
        print('[img]',r['images'])
# 基线
print('基线 total',con.execute('select count(*) c from questions').fetchone()['c'],
      'pool',con.execute('select count(*) c from questions where pickable=1').fetchone()['c'])
con.close()
