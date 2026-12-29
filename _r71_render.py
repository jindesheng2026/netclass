# -*- coding: utf-8 -*-
import os, sys, sqlite3, re
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
import app
c=sqlite3.connect(r"data\app.db",timeout=900)
stem,ans,ana,qt=c.execute("SELECT stem,answer,analysis,qtype FROM questions WHERE id=1953034").fetchone()
app.url_for = lambda endpoint, **kw: "/m/%(rid)s/%(fn)s" % kw
with app.app.app_context():
    for fld,txt in [("qtype",qt),("stem",stem),("answer",ans),("analysis",ana)]:
        if fld=="qtype": print("qtype",txt); continue
        html=app.render_q(txt,737938)
        print("="*16,fld); print(html[:400])
c.close()
