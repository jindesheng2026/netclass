# -*- coding: utf-8 -*-
import os, sys, sqlite3, json
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
for q in con.execute('SELECT id,seq,qtype,answer,has_answer,analysis,images,stem FROM questions WHERE resource_id=731722 ORDER BY seq'):
    ana=q['analysis'] or ''
    im=json.loads(q['images']) if q['images'] else []
    flag='★错挂' if ('方程组' in ana and ('设' in ana or '解得' in ana)) else ''
    print(q['seq'],q['id'],q['qtype'],'has',q['has_answer'],'ans',repr(q['answer'])[:34],'img',len(im),flag)
    print('   题干:',(q['stem'] or '')[:34])
    print('   解析头:',ana[:46].replace('\n',' '))
con.close()
