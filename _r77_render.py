# -*- coding: utf-8 -*-
import os, sys, sqlite3
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
import app
c=sqlite3.connect(r"data\app.db",timeout=900)
app.url_for=lambda endpoint,**kw:"/m/%(rid)s/%(fn)s"%kw
with app.app.app_context():
    for q,rid in ((1956824,738040),(1291840,27562)):
        stem,ans,ana,imgs=c.execute("SELECT stem,answer,analysis,images FROM questions WHERE id=?",(q,)).fetchone()
        print("="*60,q)
        print("STEM:",app.render_q(stem,rid))
        print("ANS :",ans)
        print("ANA :",app.render_q(ana,rid)[:400])
        print("IMGS:",imgs)
c.close()
