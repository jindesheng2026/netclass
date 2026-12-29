# -*- coding: utf-8 -*-
import sqlite3, os, sys, json, re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
from app import app as flask_app, render_q
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
q=db.execute("SELECT stem,analysis,resource_id FROM questions WHERE id=1731168").fetchone()
rid=q['resource_id']
with flask_app.test_request_context('/'):
    html=render_q(q['stem'], rid)
for m in re.finditer(r'<img[^>]*>',html):
    tag=m.group(0)
    src=re.search(r'src="([^"]+)"',tag).group(1)
    st=re.search(r'style="([^"]*)"',tag)
    cls=re.search(r'class="([^"]*)"',tag)
    print(os.path.basename(src),'|',cls.group(1) if cls else '-','|',st.group(1) if st else 'no-style')
db.close()
