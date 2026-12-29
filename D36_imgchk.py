# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, json
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
img=re.compile(r'【IMG:([^\]]*)】')
for qid in (1705932,1705933,1705935):
    q=db.execute('SELECT * FROM questions WHERE id=?',(qid,)).fetchone()
    refs=img.findall(q['answer'] or '')
    print('='*60,qid,'rid',q['resource_id'],'qtype',q['qtype'])
    print('题干:',(q['stem'] or '')[:90])
    print('答案:',repr((q['answer'] or '')[:120]))
    for f in refs:
        p=os.path.join(config.DATA_DIR,'media',str(q['resource_id']),f)
        print('  ',f,os.path.exists(p), os.path.getsize(p) if os.path.exists(p) else '-')
db.close()
