# -*- coding: utf-8 -*-
import os, sys, sqlite3, re
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
import app
c=sqlite3.connect(r"data\app.db",timeout=900)
r=c.execute("SELECT stem,answer,analysis FROM questions WHERE id=2109015").fetchone()
app.url_for = lambda endpoint, **kw: "/m/%(rid)s/%(fn)s" % kw
with app.app.app_context():
    for fld,txt in zip(["stem","answer","analysis"],r):
        html=app.render_q(txt,742131)
        leftover=[ch for ch in "骣桫ç÷" if ch in html]
        print("="*20,fld,"残留乱码:",leftover)
        text=re.sub(r"<[^>]+>","",html)
        print(text[:300])
c.close()
