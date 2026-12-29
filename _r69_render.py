# -*- coding: utf-8 -*-
import os, sys, sqlite3, re
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
import app
c=sqlite3.connect(r"data\app.db",timeout=900)
stem,ans,ana=c.execute("SELECT stem,answer,analysis FROM questions WHERE id=1942530").fetchone()
app.url_for = lambda endpoint, **kw: "/m/%(rid)s/%(fn)s" % kw
with app.app.app_context():
    for fld,txt in [("stem",stem),("answer",ans),("analysis",ana)]:
        html=app.render_q(txt,737534)
        print("="*16,fld); print(re.sub(r"<[^>]+>","",html)[:260])
c.close()
