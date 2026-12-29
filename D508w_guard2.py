# -*- coding: utf-8 -*-
import os,sys,sqlite3
ROOT=r'E:\jin\netclass'; os.chdir(ROOT); sys.path.insert(0,ROOT)
import config
c=sqlite3.connect(config.DB_PATH); c.row_factory=sqlite3.Row
EX={1203066,1202862,1048129,143400,807060}
for qid in (1957751,1946199):
    g=c.execute('SELECT count(*) FROM golden_truth WHERE qid=?',(qid,)).fetchone()[0]
    a=c.execute('SELECT count(*) FROM answers WHERE question_id=?',(qid,)).fetchone()[0]
    m=c.execute('SELECT count(*) FROM manual_block WHERE qid=?',(qid,)).fetchone()[0]
    q=c.execute('SELECT id,answer,has_answer FROM questions WHERE id=?',(qid,)).fetchone()
    print(qid,'GT',g,'ANS',a,'MB',m,'EX',qid in EX,'| answer=',repr(q['answer']),'has_answer',q['has_answer'])
print('--- answer 含 √( 范式抽样 ---')
for q in c.execute("SELECT answer FROM questions WHERE answer LIKE '%√(%' LIMIT 6"):
    print(' ',repr(q['answer']))
c.close()
