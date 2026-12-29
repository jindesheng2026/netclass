# -*- coding: utf-8 -*-
import sqlite3, os, sys
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
import app
c=sqlite3.connect(r"data\app.db",timeout=900000); c.row_factory=sqlite3.Row
app.url_for=lambda endpoint,**kw:"/m/%(rid)s/%(fn)s"%kw
for qid in (2110349,2108356):
    r=c.execute("SELECT id,resource_id,stem FROM questions WHERE id=?",(qid,)).fetchone()
    with app.app.app_context():
        h=app.render_q(r['stem'],r['resource_id'])
    print("="*50,qid)
    print(h)
c.close()
