# -*- coding: utf-8 -*-
import os, sys, sqlite3, re
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
import app
c=sqlite3.connect(r"data\app.db",timeout=900)
stem=c.execute("SELECT stem FROM questions WHERE id=2109015").fetchone()[0]
app.url_for = lambda endpoint, **kw: "/m/%(rid)s/%(fn)s" % kw
with app.app.app_context():
    html=app.render_q(stem,742131)
print(html[:1600])
c.close()
