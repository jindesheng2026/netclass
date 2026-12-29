# -*- coding: utf-8 -*-
import os, sys, sqlite3
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
import app
c=sqlite3.connect(r"data\app.db",timeout=900)
stem,ans,qt=c.execute("SELECT stem,answer,qtype FROM questions WHERE id=1292774").fetchone()
app.url_for = lambda endpoint, **kw: "/m/%(rid)s/%(fn)s" % kw
with app.app.app_context():
    print("qtype",qt)
    print("--- stem html ---"); print(app.render_q(stem,27644))
    print("--- answer html ---"); print(app.render_q(ans,27644))
c.close()
