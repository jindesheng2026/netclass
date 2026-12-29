# -*- coding: utf-8 -*-
import os, sys, sqlite3
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
import app
c=sqlite3.connect(r"data\app.db",timeout=900)
stem,ans,ana,qt=c.execute("SELECT stem,answer,analysis,qtype FROM questions WHERE id=1282443").fetchone()
app.url_for = lambda endpoint, **kw: "/m/%(rid)s/%(fn)s" % kw
with app.app.app_context():
    print("qtype",qt)
    print("--- stem ---"); print(app.render_q(stem,26588))
    print("--- answer ---"); print(app.render_q(ans,26588))
    print("analysis empty:", not (ana or "").strip())
c.close()
