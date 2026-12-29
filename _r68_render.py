# -*- coding: utf-8 -*-
import os, sys, sqlite3, re
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
import app
c=sqlite3.connect(r"data\app.db",timeout=900)
app.url_for = lambda endpoint, **kw: "/m/%(rid)s/%(fn)s" % kw
with app.app.app_context():
    for qid,rid in [(1968281,738576),(2153120,741246)]:
        stem,ans,ana,img=c.execute("SELECT stem,answer,analysis,images FROM questions WHERE id=?",(qid,)).fetchone()
        html=app.render_q(stem,rid)
        text=re.sub(r"<[^>]+>","",html)
        print("="*18,"#",qid)
        print("stem:",text)
        print("ans:",ans,"| ana:",ana)
        print("img:",img)
c.close()
