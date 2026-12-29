# -*- coding: utf-8 -*-
import os, sys, sqlite3, json
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
for qid in (1865968,2126101):
    q=con.execute("SELECT q.*,r.path,r.name FROM questions q LEFT JOIN resources r ON r.id=q.resource_id WHERE q.id=?",(qid,)).fetchone()
    g=con.execute('SELECT COUNT(*) c FROM golden_truth WHERE qid=?',(qid,)).fetchone()['c']
    a=con.execute('SELECT COUNT(*) c FROM answers WHERE question_id=?',(qid,)).fetchone()['c']
    m=con.execute('SELECT COUNT(*) c FROM manual_block WHERE qid=?',(qid,)).fetchone()['c']
    opt=json.loads(q['options']) if q['options'] else []
    im=json.loads(q['images']) if q['images'] else []
    print('='*72)
    print(qid,'rid',q['resource_id'],'seq',q['seq'],q['qtype'],'护栏 g/a/m',g,a,m,'ans=',repr(q['answer']))
    print('源:',q['name'],'\n路径存在:',os.path.exists(q['path'] or ''))
    print('选项:',[o[:30] for o in opt],'imgs:',im)
    print('题干:',(q['stem'] or '')[:200])
    print('解析:',(q['analysis'] or '')[:300])
con.close()
