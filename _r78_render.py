# -*- coding: utf-8 -*-
import os, sys, sqlite3
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
import app
c=sqlite3.connect(r"data\app.db",timeout=900)
app.url_for=lambda endpoint,**kw:"/m/%(rid)s/%(fn)s"%kw
with app.app.app_context():
    for q,rid in ((1956824,738040),(1291840,27562)):
        stem,ans,ana,qt=c.execute("SELECT stem,answer,analysis,qtype FROM questions WHERE id=?",(q,)).fetchone()
        print("="*60,q,qt)
        print("STEM:",app.render_q(stem,rid))
        print("ANS :",app.render_q(ans,rid))
        print("ANA :",app.render_q(ana,rid))
c.close()
