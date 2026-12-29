# -*- coding: utf-8 -*-
import os,sqlite3,sys
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
EX={1203066,1202862,1048129,143400,807060}
c=sqlite3.connect(config.DB_PATH)
for qid in [153600,152938,1571168,1571427,1571468,144464]:
    g=c.execute('SELECT count(*) FROM golden_truth WHERE qid=?',(qid,)).fetchone()[0]
    a=c.execute('SELECT count(*) FROM answers WHERE question_id=?',(qid,)).fetchone()[0]
    m=c.execute('SELECT count(*) FROM manual_block WHERE qid=?',(qid,)).fetchone()[0]
    print(qid,'g',g,'a',a,'m',m,'EX',qid in EX,'护栏命中' if (g+a+m>0 or qid in EX) else 'OK')
c.close()
