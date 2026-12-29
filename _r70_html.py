# -*- coding: utf-8 -*-
import os, sys, sqlite3
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
import app
c=sqlite3.connect(r"data\app.db",timeout=900)
ans,ana=c.execute("SELECT answer,analysis FROM questions WHERE id=1949183").fetchone()
app.url_for = lambda endpoint, **kw: "/m/%(rid)s/%(fn)s" % kw
with app.app.app_context():
    print("ANS HTML:",app.render_q(ans,737818))
    h=app.render_q(ana,737818)
    import re
    print("ANA 含sup:", "<sup>" in h)
    print(re.findall(r".{6}<sup>.*?</sup>.{4}", h))
c.close()
