# -*- coding: utf-8 -*-
import sqlite3, os, sys
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
for k,t in [('total',"SELECT COUNT(*) FROM questions"),('pool',"SELECT COUNT(*) FROM questions WHERE pickable=1"),
 ('golden',"SELECT COUNT(*) FROM golden_truth"),('answers',"SELECT COUNT(DISTINCT question_id) FROM answers"),
 ('manual',"SELECT COUNT(*) FROM manual_block")]:
    print(k,db.execute(t).fetchone()[0])
print('D31b 留痕',db.execute("SELECT COUNT(*) FROM q_review_log WHERE uid='d31b'").fetchone()[0])
print('D31b 归档',db.execute("SELECT COUNT(*) FROM _pool_del_bak_full WHERE src='D31b'").fetchone()[0])
ids=[1064934,1064936,1250977,1247508,1740049,1738708,1740764,1740765,2189020]
for i in ids:
    q=db.execute("SELECT stem,answer FROM questions WHERE id=?",(i,)).fetchone()
    ok='^(' in (q['stem'] or '')
    print('#%d ans=[%s] 括号还原=%s'%(i,q['answer'],ok))
db.close()
