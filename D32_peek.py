# -*- coding: utf-8 -*-
import sqlite3, os, sys
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
Q=1756071
EX={1203066,1202862,1048129,143400,807060}
q=db.execute("SELECT * FROM questions WHERE id=?",(Q,)).fetchone()
if not q:
    print('NOT FOUND'); db.close(); sys.exit()
for k in q.keys():
    v=q[k]
    if k in ('stem','options','answer','analysis'): v=(v or '').replace(chr(10),' / ')
    print('%s: %s'%(k,v))
print('--- 护栏 ---')
print('EX',Q in EX)
print('golden',db.execute("SELECT COUNT(*) FROM golden_truth WHERE qid=?",(Q,)).fetchone()[0])
print('answers',db.execute("SELECT COUNT(*) FROM answers WHERE question_id=?",(Q,)).fetchone()[0])
print('manual',db.execute("SELECT COUNT(*) FROM manual_block WHERE qid=?",(Q,)).fetchone()[0])
r=db.execute("SELECT id,name,path,ext,quality,question_count,answer_count,parse_status,src_noans,is_answer_key FROM resources WHERE id=?",(q['resource_id'],)).fetchone()
print('--- 资源 ---')
for k in r.keys(): print('%s: %s'%(k,r[k]))
db.close()
