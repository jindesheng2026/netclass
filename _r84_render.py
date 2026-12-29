# -*- coding: utf-8 -*-
import sqlite3, os, sys, html, re
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
import app
c=sqlite3.connect(r"data\app.db",timeout=900000); c.row_factory=sqlite3.Row
r=c.execute("SELECT id,resource_id,stem,options,answer,analysis,images FROM questions WHERE id=1864612").fetchone()
app.url_for=lambda endpoint,**kw:"/m/%(rid)s/%(fn)s"%kw
with app.app.app_context():
    h=app.render_q(r['stem'],r['resource_id'])
print("=== STEM HTML ===")
print(h[:1500])
print("\n=== OPTIONS ===")
for o in __import__('json').loads(r['options']):
    print(repr(o))
print("\nANALYSIS:",repr(r['analysis']))
c.close()
