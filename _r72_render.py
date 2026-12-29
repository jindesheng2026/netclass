# -*- coding: utf-8 -*-
import os, sys, sqlite3, re
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
import app
c=sqlite3.connect(r"data\app.db",timeout=900)
for qid,rid in ((1271974,25037),(1272093,25045)):
    stem,ans,ana,qt=c.execute("SELECT stem,answer,analysis,qtype FROM questions WHERE id=?",(qid,)).fetchone()
    app.url_for = lambda endpoint, **kw: "/m/%(rid)s/%(fn)s" % kw
    with app.app.app_context():
        print("="*25,qid,qt)
        print("--- stem html ---"); print(app.render_q(stem,rid))
        print("--- answer html ---"); print(app.render_q(ans,rid))
        print("analysis empty:", not (ana or "").strip())
c.close()
