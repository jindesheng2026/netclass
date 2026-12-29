# -*- coding: utf-8 -*-
import sqlite3, os, sys
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
import app
c=sqlite3.connect(r"data\app.db",timeout=900000); c.row_factory=sqlite3.Row
app.url_for=lambda endpoint,**kw:"/m/%(rid)s/%(fn)s"%kw
r=c.execute("SELECT id,resource_id,stem,analysis FROM questions WHERE id=1967995").fetchone()
with app.app.app_context():
    h=app.render_q(r['stem'],r['resource_id'])
print("=== STEM HTML ==="); print(h)
with app.app.app_context():
    ha=app.render_q(r['analysis'],r['resource_id'])
print("=== ANA HTML ==="); print(ha[:600])
c.close()
