# -*- coding: utf-8 -*-
import os,sqlite3,sys
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
c=sqlite3.connect(config.DB_PATH); c.row_factory=sqlite3.Row
for qid in [1291570,1291579,1291575]:
    q=c.execute('SELECT stem,answer,analysis FROM questions WHERE id=?',(qid,)).fetchone()
    print('='*60,qid)
    print('STEM',q['stem'])
    print('ANS ',repr(q['answer']))
# 库内因式分解答案样本
print('--- 因式分解答案惯例样本 ---')
for r in c.execute("""SELECT id,answer FROM questions WHERE kp='因式分解' AND answer<>'' AND answer NOT LIKE '%解：%' AND answer NOT LIKE '%原式%' LIMIT 12"""):
    print(r['id'],repr(r['answer'][:50]))
c.close()
