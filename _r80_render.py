# -*- coding: utf-8 -*-
import os, sys, sqlite3
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
import app
c=sqlite3.connect(r"E:\jin\netclass\data\app.db",timeout=900)
app.url_for=lambda endpoint,**kw:"/m/%(rid)s/%(fn)s"%kw
with app.app.app_context():
    stem,ans,ana,img=c.execute("SELECT stem,answer,analysis,images FROM questions WHERE id=2132125").fetchone()
    print("STEM:\n",app.render_q(stem,740276))
    print("ANS :",app.render_q(ans,740276))
    print("ANA :\n",app.render_q(ana,740276))
    print("IMG :",img)
c.close()
