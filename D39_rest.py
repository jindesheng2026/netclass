# -*- coding: utf-8 -*-
import os, sys, sqlite3, json
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
REST=[1901125,1901128,1946993,1947138,1947139,1946895,1950379,1950388,1951844,1952840,1964791,2228508]
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
for qid in REST:
    q=con.execute('SELECT * FROM questions WHERE id=?',(qid,)).fetchone()
    if not q: print('#%s 不在库'%qid); continue
    opts=json.loads(q['options']) if q['options'] else []
    im=json.loads(q['images']) if q['images'] else []
    print('='*66)
    print('#%s rid%s seq=%s qtype=%s 库答=%s has=%s 图=%d'%(qid,q['resource_id'],q['seq'],q['qtype'],repr(q['answer']),q['has_answer'],len(im)))
    print('STEM:',(q['stem'] or '')[:80])
    print('OPTS:',[o[:26] for o in opts])
    ana=q['analysis'] or ''
    print('ANA首句:',ana[:40])
con.close()
