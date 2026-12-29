# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, json
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config, app
from app import app as flask_app, render_q
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
Q=1727070
q=db.execute("SELECT * FROM questions WHERE id=?",(Q,)).fetchone()
if not q: print('NOT FOUND'); db.close(); sys.exit()
for k in ('id','resource_id','qtype','sub','stem','options','answer','analysis','images'):
    v=q[k]
    if k in ('stem','options','answer','analysis'): v=(v or '').replace('\n',' / ')
    print('%s: %s'%(k,v))
rid=q['resource_id']
with flask_app.test_request_context('/'):
    for label,txt in [('STEM',q['stem']),('OPT',q['options']),('ANA',q['analysis'])]:
        if not txt: continue
        html=render_q(txt,rid,opt=(label=='OPT'))
        print('='*15,label)
        for m in re.finditer(r'<img[^>]*>',html):
            t=m.group(0)
            src=re.search(r'src="([^"]+)"',t).group(1)
            st=re.search(r'style="([^"]*)"',t)
            cls=re.search(r'class="([^"]*)"',t)
            print(' ',os.path.basename(src),'|',cls.group(1) if cls else '-','|',st.group(1) if st else 'no-style')
db.close()
