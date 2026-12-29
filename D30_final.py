# -*- coding: utf-8 -*-
import sqlite3, os, sys
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
for k,t in [('total',"SELECT COUNT(*) FROM questions"),('pool',"SELECT COUNT(*) FROM questions WHERE pickable=1"),
 ('golden',"SELECT COUNT(*) FROM golden_truth"),('answers',"SELECT COUNT(DISTINCT question_id) FROM answers"),
 ('manual',"SELECT COUNT(*) FROM manual_block")]:
    print(k,db.execute(t).fetchone()[0])
# 留痕计数
print('D30-FIX',db.execute("SELECT COUNT(*) FROM q_review_log WHERE uid='d30' AND action='FIX'").fetchone()[0])
print('D30-DEL',db.execute("SELECT COUNT(*) FROM q_review_log WHERE uid='d30' AND action='DELETE'").fetchone()[0])
db.close()
