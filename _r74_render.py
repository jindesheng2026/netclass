# -*- coding: utf-8 -*-
import os, sys, sqlite3, json
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
import app
c=sqlite3.connect(r"data\app.db",timeout=900)
stem,ans,ana,opts,qt=c.execute("SELECT stem,answer,analysis,options,qtype FROM questions WHERE id=1945589").fetchone()
app.url_for = lambda endpoint, **kw: "/m/%(rid)s/%(fn)s" % kw
with app.app.app_context():
    print("qtype",qt,"answer",ans)
    print("OPTIONS",json.loads(opts))
    print("--- stem ---"); print(app.render_q(stem,737632))
    print("--- analysis tail ---"); print(app.render_q(ana,737632)[-160:])
c.close()
