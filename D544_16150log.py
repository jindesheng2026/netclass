# -*- coding: utf-8 -*-
import os,sys,sqlite3,json
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH,uri=True); con.row_factory=sqlite3.Row
# 历史日志 rid16150
for r in con.execute("SELECT qid,code,action,detail,uid,at FROM q_review_log WHERE rid=16150 ORDER BY qid,id"):
    print(r['qid'],r['code'],r['action'],r['uid'],repr(r['detail'])[:60])
print('--- 留档表 rid16150 ---')
for r in con.execute("SELECT qid,src,qtype,has_answer FROM _pool_del_bak_full WHERE rid=16150 ORDER BY qid"):
    print(dict(r))
con.close()
