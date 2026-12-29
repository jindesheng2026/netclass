# -*- coding: utf-8 -*-
import os, sys, sqlite3
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
EX={1203066,1202862,1048129,143400,807060}
CAN=[1482665,1482719,1482741,1483000,1857022,1879457,1881139,1881144,1881899,1956964,
 1947038,1947007,2090702,2127105,2135522,2148023,2148040]
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True)
for qid in CAN:
    g=con.execute('SELECT COUNT(*) c FROM golden_truth WHERE qid=?',(qid,)).fetchone()[0]
    a=con.execute('SELECT COUNT(*) c FROM answers WHERE question_id=?',(qid,)).fetchone()[0]
    m=con.execute('SELECT COUNT(*) c FROM manual_block WHERE qid=?',(qid,)).fetchone()[0]
    print(qid,'g/a/m',g,a,m,'豁免' if qid in EX else '')
con.close()
